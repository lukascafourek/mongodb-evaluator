"""Run both queries against independently initialized instances, then grade their rows."""
import hashlib
import json
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from deepdiff import DeepDiff
from pymongo import timeout
from Comparator.evaluation.model import UnsupportedCase
from Comparator.parsing.read_commands import READ_METHODS, read_command, split_terminal_window
from Comparator.parsing.results import ResultLimitError, parse_bson_rows, parse_result
from Comparator.runtime.mongodb import IMAGE, SeededInstance, database_state, seeded_instance

SEED = (Path(__file__).resolve().parents[1] / "BasicTests/dataset" / "prague_course_dataset_en_ascii.mongodb.js")
QUERY_TIMEOUT_SECONDS = 8

def bounded_rows(values, *, distinct=False):
    """Keep the number of returned rows within a reasonable limit, and parse them into a structured result."""
    try:
        return parse_bson_rows(values, distinct=distinct)
    except ResultLimitError as exc:
        raise UnsupportedCase(str(exc)) from exc

def query_rows(db, command):
    """Run a single query against a seeded database and return its rows."""
    if command.method not in READ_METHODS:
        raise UnsupportedCase("Unsupported live read method")
    if (command.method != "find" and command.modifiers
            or any(method not in {"sort", "skip", "limit"} for method, _ in command.modifiers)):
        raise UnsupportedCase("Unsupported live cursor modifiers")
    coll = db[command.collection]
    with timeout(QUERY_TIMEOUT_SECONDS):
        if command.method == "distinct":
            return bounded_rows(coll.distinct(*command.arguments), distinct=True)
        if command.method == "countDocuments":
            query_filter = command.arguments[0] if command.arguments else {}
            count = coll.count_documents(query_filter, allowDiskUse=False)
            return parse_result(str(count), shape="scalar")
        if command.method in {"find", "findOne"}:
            cursor = coll.find(*command.arguments).allow_disk_use(False)
            if command.method == "findOne":
                cursor = cursor.limit(1)
            for method, value in command.modifiers:
                if method == "sort":
                    cursor = cursor.sort(list(value.items()))
                elif method == "skip":
                    cursor = cursor.skip(value)
                else:
                    cursor = cursor.limit(value)
        else:
            cursor = coll.aggregate(command.arguments[0], allowDiskUse=False)
        with cursor:
            result = bounded_rows(cursor)
            return replace(result, shape="document") if command.method == "findOne" else result

@dataclass
class DatabasePair:
    """Reference and student databases seeded from the same inventory, with evidence of their initial state."""
    image: str
    seed_hash: str
    instances: dict[str, SeededInstance]
    inventory: dict[str, int]

    def check_state(self, evidence):
        """Record the initial state of both databases and verify they match the shared seed inventory."""
        evidence.update(imageId=self.image, seedSha256=self.seed_hash, instances={})
        states = {}
        for side, instance in self.instances.items():
            state = database_state(instance.database)
            evidence["instances"][side] = {"container": instance.name, "initialState": state}
            if {k: v["documents"] for k, v in state.items()} != self.inventory:
                raise RuntimeError("Loaded database does not match the expected seed inventory")
            states[side] = state
        evidence["sameInitialState"] = states["reference"] == states["student"]
        if not evidence["sameInitialState"]:
            differences = DeepDiff(states["reference"], states["student"])
            evidence["initialStateDifferences"] = json.loads(differences.to_json())
            raise RuntimeError("Initial MongoDB states differ")
        return states["reference"]

@contextmanager
def live_pair(seed_path=SEED, inventory=(("students", 40), ("subjects", 20))):
    """Seed two independent MongoDB instances from the same inventory and yield them as a DatabasePair."""
    seed = seed_path.read_bytes()
    script = seed.decode("utf-8")
    with (seeded_instance(IMAGE, script) as reference,
          seeded_instance(reference.image_id, script) as student):
        if student.image_id != reference.image_id:
            raise RuntimeError("MongoDB containers use different images")
        yield DatabasePair(reference.image_id, hashlib.sha256(seed).hexdigest(),
                           {"reference": reference, "student": student}, dict(inventory))

@dataclass
class MongoResults:
    """Supply the results of executing both queries against the same seeded database pair."""
    pair: DatabasePair
    evidence: dict
    baseline: dict | None = None

    def results(self, case, reference, student):
        """Run both queries against the same seeded database pair and record their results."""
        commands = (read_command(case.reference.source, reference), read_command(case.student.source, student))
        state = self.pair.check_state(self.evidence)
        if self.baseline is not None:
            self.evidence["matchesBaseline"] = self.baseline == state
            if not self.evidence["matchesBaseline"]:
                differences = DeepDiff(self.baseline, state)
                self.evidence["baselineDifferences"] = json.loads(differences.to_json())
                raise RuntimeError("Database state differs from the shared batch baseline")
        sides = []
        for side, command in zip(("reference", "student"), commands, strict=True):
            rows = query_rows(self.pair.instances[side].database, command)
            instance = self.evidence["instances"][side]
            if rows.shape == "scalar":
                instance["returnedCount"] = int(rows.scalar.data)
            else:
                instance["returnedRows"] = len(rows.occurrences)
            sides.append(rows)
        return sides[0], sides[1]

    def full_reference(self, case, reference):
        """Read the full reference query result, without any limit on the number of returned rows."""
        command = read_command(case.reference.source, reference)
        stages, _, _ = split_terminal_window(command)
        rows = query_rows(self.pair.instances["reference"].database, replace(command, arguments=[stages]))
        self.evidence["instances"]["reference"]["fullReferenceRows"] = len(rows.occurrences)
        return rows

@contextmanager
def live_providers(shared, batch, *, pair_factory=live_pair):
    """Manage the acquisition of seeded database pairs for a batch of evaluations, either shared or per-case."""
    batch["containerMode"] = "shared" if shared else "per-case"

    @contextmanager
    def per_case(folder, record):
        """Acquire two seeded databases for this evaluation only."""
        with pair_factory() as pair:
            record["runtime"] = {}
            yield MongoResults(pair, record["runtime"])

    if not shared:
        yield per_case
        return
    with pair_factory() as pair:
        batch["initialization"] = {}
        baseline = pair.check_state(batch["initialization"])

        @contextmanager
        def reuse(folder, record):
            """Attach the current case diagnostics to the shared database pair."""
            record["runtime"] = {}
            yield MongoResults(pair, record["runtime"], baseline)

        yield reuse
