"""Run both queries against independently initialized instances, then grade their rows."""
import hashlib
import json
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from deepdiff import DeepDiff
from pymongo import timeout
from Comparator.evaluation.model import UnsupportedCase
from Comparator.parsing.read_commands import read_command
from Comparator.parsing.results import ResultLimitError, parse_bson_rows
from Comparator.runtime.mongodb import IMAGE, SeededInstance, database_state, seeded_instance

SEED = (Path(__file__).resolve().parents[1] / "BasicTests/dataset" / "prague_course_dataset_en_ascii.mongodb.js")
QUERY_TIMEOUT_SECONDS = 8

def query_rows(db, command):
    """Run a single query against a seeded database and return its rows."""
    if command.method not in {"find", "aggregate"}:
        raise UnsupportedCase("Unsupported live read method")
    if (command.method == "aggregate" and command.modifiers
            or any(method not in {"sort", "skip", "limit"} for method, _ in command.modifiers)):
        raise UnsupportedCase("Unsupported live cursor modifiers")
    coll = db[command.collection]
    # The timeout context manager is used to limit the execution time of the query to avoid long-running operations.
    with timeout(QUERY_TIMEOUT_SECONDS):
        if command.method == "find":
            cursor = coll.find(*command.arguments).allow_disk_use(False)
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
            try:
                return parse_bson_rows(cursor)
            except ResultLimitError as exc:
                raise UnsupportedCase(str(exc)) from exc

@dataclass
class DatabasePair:
    """Reference and student databases seeded from the same inventory, with evidence of their initial state."""
    image: str
    seed_hash: str
    instances: dict[str, SeededInstance]

    def check_state(self, evidence):
        """Record the initial state of both databases and verify they match the shared seed inventory."""
        evidence.update(imageId=self.image, seedSha256=self.seed_hash, instances={})
        states = {}
        for side, instance in self.instances.items():
            state = database_state(instance.database)
            evidence["instances"][side] = {"container": instance.name, "initialState": state}
            if {k: v["documents"] for k, v in state.items()} != {"students": 40, "subjects": 20}:
                raise RuntimeError("Loaded database does not match the shared BasicTests seed inventory")
            states[side] = state
        evidence["sameInitialState"] = states["reference"] == states["student"]
        if not evidence["sameInitialState"]:
            differences = DeepDiff(states["reference"], states["student"])
            evidence["initialStateDifferences"] = json.loads(differences.to_json())
            raise RuntimeError("Initial MongoDB states differ")
        return states["reference"]

@contextmanager
def live_pair():
    """Acquire two seeded databases for this evaluation only, and record their initial state."""
    seed = SEED.read_bytes()
    script = seed.decode("utf-8")
    with seeded_instance(IMAGE, script) as reference:
        # The tag may move between starts. Pin the student to the image of the running reference.
        with seeded_instance(reference.image_id, script) as student:
            if student.image_id != reference.image_id:
                raise RuntimeError("MongoDB containers use different images")
            yield DatabasePair(reference.image_id, hashlib.sha256(seed).hexdigest(),
                               {"reference": reference, "student": student})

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
        for side, command in zip(("reference", "student"), commands):
            rows = query_rows(self.pair.instances[side].database, command)
            self.evidence["instances"][side]["returnedRows"] = len(rows.occurrences)
            sides.append(rows)
        return sides[0], sides[1]

@contextmanager
def live_providers(shared, batch):
    """Manage the acquisition of seeded database pairs for a batch of evaluations, either shared or per-case."""
    batch["containerMode"] = "shared" if shared else "per-case"

    @contextmanager
    def per_case(folder, record):
        """Acquire two seeded databases for this evaluation only."""
        with live_pair() as pair:
            record["runtime"] = {}
            yield MongoResults(pair, record["runtime"])

    if not shared:
        yield per_case
        return
    with live_pair() as pair:
        batch["initialization"] = {}
        baseline = pair.check_state(batch["initialization"])

        @contextmanager
        def reuse(folder, record):
            """Attach the current case diagnostics to the shared database pair."""
            record["runtime"] = {}
            yield MongoResults(pair, record["runtime"], baseline)

        yield reuse
