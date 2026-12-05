"""Tests for the live runtime evaluation and grading of queries in Docker containers."""
from contextlib import closing, contextmanager, nullcontext
import math
import os
from pathlib import Path
from shutil import copyfile
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from uuid import uuid4
import docker
from docker.errors import NotFound
from bson import BSON
from pymongo import MongoClient
from pymongo.errors import ExecutionTimeout, OperationFailure, PyMongoError
from pymongo.monitoring import CommandListener
from Comparator.evaluation.contracts.configuration import read_json
from Comparator.evaluation.adapters.basic_tests import inspect_query
from Comparator.evaluation.run_report import run_cases
from Comparator.evaluation.adapters.supported import SUPPORTED_CASES
from Comparator.parsing.read_commands import ReadCommand, read_command
from Comparator.parsing.queries import analyze_query
from Comparator.parsing.results import ResultLimitError, parse_result
from Comparator.tools.prototype_result_check import compare_grade
from Comparator.evaluation.adapters import basic_tests
from Comparator.evaluation.coordinator import evaluate
from Comparator.evaluation.model import UnsupportedCase
from Comparator.runtime.mongodb import IMAGE, SeededInstance, seeded_instance
from Comparator.runtime.live import MongoResults, QUERY_TIMEOUT_SECONDS, live_pair, query_rows

CASES = Path(__file__).resolve().parents[2] / "BasicTests/cases"
TC01 = CASES / "TC01_F1_correct_exact_reference_shape"

@contextmanager
def fake_instance(image, seed):
    """Provide a stand-in database handle for the live runtime that returns a fixed image ID."""
    yield SeededInstance("container", object(), "resolved-image")

def run_live(evidence):
    """Exercise the live runtime with a single test case and return the evaluation report."""
    with live_pair() as pair:
        return evaluate(basic_tests.load_case(TC01), MongoResults(pair, evidence), basic_tests)

class RuntimeTests(unittest.TestCase):
    """Check the live runtime behavior for a single test case and the Docker acceptance run."""

    def test_tc01_translation(self):
        """Verify that the reference query is parsed and translated correctly into a command object."""
        source = (TC01 / "ref_query.mongodb.js").read_text()
        command = read_command(source, inspect_query(source, "reference"))
        condition, projection = command.arguments
        self.assertEqual((command.method, command.collection), ("find", "students"))
        self.assertEqual(condition["address.city"], "Prague")
        regex = condition["$or"][0]["interests"]
        self.assertIn("NoSQL", regex.pattern)
        self.assertTrue(regex.try_compile().search("nosql"))
        self.assertEqual(projection["_id"], 0)
        self.assertEqual(list(command.sort.items()), [("firstName", 1), ("studentNumber", 1)])

    def test_live_arguments_use_the_inspected_source(self):
        """Prevent the runtime from executing a command that differs from the inspected source."""
        source = "db.c.find({grade:1})"
        with self.assertRaisesRegex(ValueError, "differs"):
            read_command("db.c.find({grade:2})", inspect_query(source, "query"))

    def test_shell_values_and_windows(self):
        """Decode the supported shell values and escape sequences sent to MongoDB."""
        source = r"""db.c.find({name:'O\'Neil', n:NumberLong('9007199254740993')}).skip(1).sort({z:-1,a:1}).limit(2)"""
        command = read_command(source, inspect_query(source, "query"))
        self.assertEqual(command.arguments[0]["name"], "O'Neil")
        self.assertEqual(type(command.arguments[0]["n"]).__name__, "Int64")
        self.assertEqual(command.arguments[0]["n"], 9007199254740993)
        self.assertEqual(command.modifiers, (("skip", 1), ("sort", {"z": -1, "a": 1}), ("limit", 2)))
        self.assertEqual(list(command.modifiers[1][1]), ["z", "a"])

    def test_bson_values_and_document_keys(self):
        """Preserve constructor precision, wrapper-shaped data and shell field order."""
        source = """db.c.find({a:NumberDecimal(1.25), b:{$oid:'text'}, c:1_234, 
        d:/text/s, e:NumberLong('-9223372036854775808')}).sort({'2':1,'1':-1})"""
        command = read_command(source, inspect_query(source, "query"))
        row, = command.arguments
        self.assertEqual(str(row["a"].to_decimal()), "1.25")
        self.assertEqual(row["b"], {"$oid": "text"})
        self.assertEqual(row["c"], 1234)
        self.assertTrue(row["d"].try_compile().search("text"))
        self.assertEqual(row["e"], -(2**63))
        self.assertEqual(list(command.sort), ["1", "2"])

    def test_shell_document_and_sort_order(self):
        """Match the order of document keys and sort fields observed by the server with mongosh."""
        source = ("db.c.find({nested:{z:1,'10':1,'2':2,'01':3,start:4,end:5},"
                  "array:[{10:1,2:2,4294967295:3,4294967294:4,1e21:5}]})"
                  ".sort({'10':1,'2':-1})")
        analysis = inspect_query(source, "query")
        command = read_command(source, analysis)
        document = BSON.encode(command.arguments[0]).decode()
        self.assertEqual(list(document["nested"]), ["2", "10", "z", "01", "start", "end"])
        self.assertEqual(list(document["array"][0]), ["2", "10", "4294967294", "4294967295", "1e+21"])
        self.assertEqual(list(command.sort.items()), [("2", -1), ("10", 1)])
        self.assertEqual(tuple(command.sort.items()), analysis.sorts[0].fields)
        source = "db.c.aggregate([{$sort:{'10':1,'2':-1}}])"
        analysis = inspect_query(source, "query")
        command = read_command(source, analysis)
        stages, = command.arguments
        self.assertEqual(tuple(stages[0]["$sort"].items()), (("2", -1), ("10", 1)))
        self.assertEqual(tuple(stages[0]["$sort"].items()), analysis.sorts[0].fields)

    def test_shell_sort_order_docker(self):
        """Compare the order of document keys and sort fields observed by the server with mongosh."""
        if not (os.environ.get("COMPARATOR_SHARED_TEST") == "1" or os.environ.get("COMPARATOR_LIVE_TEST") == "1"):
            self.skipTest("requires Docker")
        seed = """db.c.insertMany([{_id:'a','2':2,'10':2}, {_id:'b','2':1,'10':0}, {_id:'c','2':2,'10':1}]);"""
        with seeded_instance(IMAGE, seed) as instance:
            for source in ("db.c.find({}).sort({'10':1,'2':-1})", "db.c.aggregate([{$sort:{'10':1,'2':-1}}])"):
                with self.subTest(source=source):
                    command = read_command(source, inspect_query(source, "query"))
                    rows = query_rows(instance.database, command)
                    self.assertEqual([row.field("_id").data for row in rows.occurrences], ["c", "a", "b"])

    def test_shell_numeric_bson_types(self):
        """Match server-observed types at both Int32 boundaries and preserve signed zero."""
        from bson import BSON, Int64
        source = ("db.c.find({values:[-2147483649,-2147483648,2147483647,2147483648,-0,1.25,"
                  "NumberLong(2147483648),NumberInt('-3')]}).skip(2147483648)")
        command = read_command(source, inspect_query(source, "query"))
        values = BSON.encode(command.arguments[0]).decode()["values"]
        self.assertEqual([type(v) for v in values], [float, int, int, float, float, float, Int64, int])
        self.assertEqual(values, [-2147483649, -2147483648, 2147483647, 2147483648, 0, 1.25, 2147483648, -3])
        self.assertEqual(math.copysign(1, values[4]), -1)
        self.assertIs(type(command.modifiers[0][1]), int)

    def test_reject_lossy_shell_conversions(self):
        """Reject dates and numbers that shell constructors could silently normalize."""
        for literal in ("NumberInt(2147483648)", "NumberLong('9223372036854775808')",
                        "NumberInt(1.5)", "9007199254740993", "ISODate('2023-02-29')", "/a/g"):
            with self.subTest(literal=literal), self.assertRaises(ValueError):
                source = f"db.c.find({{v:{literal}}})"
                read_command(source, inspect_query(source, "query"))

    def test_translation_reuses_frozen_syntax(self):
        """Preserve BSON types and translate an inspected query without invoking Node again."""
        source = """db.c.find({large:NumberLong('9007199254740993'), marker:{$numberLong:'7'}, 
        id:ObjectId('507f1f77bcf86cd799439011')})"""
        analysis = inspect_query(source, "query")
        with self.assertRaises(TypeError):
            analysis.argument_nodes[0][1][0]["properties"] = ()
        with patch("Comparator.parsing.queries.run", side_effect=AssertionError("unexpected reparse")):
            args, = read_command(source, analysis).arguments
        self.assertEqual(type(args["large"]).__name__, "Int64")
        self.assertEqual(args["marker"], {"$numberLong": "7"})
        self.assertEqual(type(args["id"]).__name__, "ObjectId")

    def test_typed_pipeline_arguments(self):
        """Decode the supported shell values and escape sequences sent to MongoDB in aggregation pipelines."""
        source = """db.c.aggregate([{$set:{day:ISODate('2024-02-29')}},{$count:'n'}],{promoteValues:false})"""
        command = read_command(source, inspect_query(source, "query"))
        stages, = command.arguments
        self.assertEqual(stages[0]["$set"]["day"].isoformat(), "2024-02-29T00:00:00")
        self.assertEqual(stages[1], {"$count": "n"})
        for invalid in ("{promoteValues:true}", "{allowDiskUse:true}", "{promoteValues:dynamic}"):
            with self.subTest(options=invalid), self.assertRaises(ValueError):
                inspect_query(source.replace("{promoteValues:false}", invalid), "query")

    def test_state_checks_and_cleanup(self):
        """Verify that the runtime detects state changes and cleans up the database instances."""
        active = []

        @contextmanager
        def instance(image, seed):
            """Yield a stand-in database handle for the runtime lifecycle check."""
            handle = object()
            active.append(handle)
            try:
                yield SeededInstance(str(id(handle)), handle, "same-image")
            finally:
                active.remove(handle)

        state = {"students": {"documents": 40, "dataSha256": "a"}, "subjects": {"documents": 20}}
        changed = {**state, "students": {"documents": 40, "dataSha256": "b"}}
        rows = parse_result('[{"studentNumber":"test"}]', shape="rows")
        with (patch("Comparator.runtime.live.seeded_instance", side_effect=instance),
              patch("Comparator.runtime.live.database_state", side_effect=[state, changed, state, state]),
              patch("Comparator.runtime.live.query_rows", return_value=rows) as execute):
            evidence = {}
            with self.assertRaisesRegex(RuntimeError, "states differ"):
                run_live(evidence)
            self.assertFalse(evidence["sameInitialState"])
            self.assertIn("values_changed", evidence["initialStateDifferences"])
            execute.assert_not_called()
            self.assertFalse(active)
            self.assertEqual(run_live({})["verdict"], "CORRECT")
            self.assertEqual(execute.call_count, 2)
            self.assertFalse(active)

    def test_shared_batch_detects_equal_drift(self):
        """Reject a batch run when the reference and student instances drift in the same way from the initial state."""
        state = {"students": {"documents": 40, "dataSha256": "initial"}, "subjects": {"documents": 20}}
        drift = {**state, "students": {"documents": 40, "dataSha256": "changed"}}
        with (patch("Comparator.runtime.live.seeded_instance", side_effect=fake_instance) as start,
              patch("Comparator.runtime.live.database_state", side_effect=[state, state, drift, drift]),
              patch("Comparator.runtime.live.query_rows") as execute):
            report = run_cases([TC01], "batch", live=True, shared=True)
        record, = report["cases"]
        self.assertEqual([call.args[0] for call in start.call_args_list], [IMAGE, "resolved-image"])
        self.assertEqual(record["status"], "error")
        self.assertTrue(record["runtime"]["sameInitialState"])
        self.assertFalse(record["runtime"]["matchesBaseline"])
        self.assertIn("values_changed", record["runtime"]["baselineDifferences"])
        execute.assert_not_called()

    def test_image_mismatch_releases_both_instances(self):
        """Reject mismatched images before evaluation and close both contexts."""
        released = []

        @contextmanager
        def instance(image, seed):
            """Stand in for a daemon returning a different image for the second start."""
            try:
                yield SeededInstance("container", object(), "first" if image == IMAGE else "other")
            finally:
                released.append(image)

        with patch("Comparator.runtime.live.seeded_instance", side_effect=instance):
            with self.assertRaisesRegex(RuntimeError, "different images"), live_pair():
                self.fail("Mismatched containers were accepted")
        self.assertEqual(released, ["first", IMAGE])

    def test_supported_cases_docker(self):
        """Check that the supported cases run in Docker and produce the expected runtime report."""
        shared = os.environ.get("COMPARATOR_SHARED_TEST") == "1"
        if not shared and os.environ.get("COMPARATOR_LIVE_TEST") != "1":
            self.skipTest("requires Docker")
        with tempfile.TemporaryDirectory() as tmp:
            folders = []
            for case_id in SUPPORTED_CASES:
                folder = Path(tmp) / case_id
                folder.mkdir()
                for name in ("query_provenance.json", "comparison.json",
                             "ref_query.mongodb.js", "student_query.mongodb.js"):
                    copyfile(CASES / case_id / name, folder / name)
                folders.append(folder)
            report = run_cases(folders, "batch", live=True, shared=shared)
        self.assertNotIn("runtimeError", report)
        self.assertEqual(report["source"], "mongodb")
        self.assertEqual([r["caseId"] for r in report["cases"]], list(SUPPORTED_CASES))
        used_containers = set()
        executed_cases = 0
        for record in report["cases"]:
            source = CASES / record["caseId"]
            with self.subTest(case_id=source.name):
                self.assertEqual(record["status"], "graded", record.get("error"))
                expected = read_json(source / "expected.json")
                self.assertEqual(compare_grade(expected, record["grade"]), [])
                if expected["verdict"] == "CONFIG_ERROR":
                    self.assertNotIn("runtime", record)
                    continue
                executed_cases += 1
                evidence = record["runtime"]
                self.assertRegex(evidence["imageId"], r"^sha256:[0-9a-f]{64}$")
                self.assertTrue(evidence["sameInitialState"])
                instances = evidence["instances"]
                self.assertNotEqual(instances["reference"]["container"], instances["student"]["container"])
                self.assertEqual(instances["reference"]["initialState"], instances["student"]["initialState"])
                for side, fixture in (("reference", "ref_result.out"), ("student", "stud_result.out")):
                    instance = instances[side]
                    if shared:
                        initial = report["initialization"]["instances"][side]
                        self.assertEqual(instance["container"], initial["container"])
                        self.assertEqual(instance["initialState"], initial["initialState"])
                        self.assertTrue(evidence["matchesBaseline"])
                    used_containers.add(instance["container"])
                    result = read_json(source / fixture)
                    if isinstance(result, list):
                        self.assertEqual(instance["returnedRows"], len(result))
                    elif isinstance(result, dict) or result is None:
                        self.assertEqual(instance["returnedRows"], int(result is not None))
                    else:
                        self.assertEqual(instance["returnedCount"], result)
        self.assertEqual(len(used_containers), 2 if shared else 2 * executed_cases)

class SandboxTests(unittest.TestCase):
    """Verify that the live runtime enforces the read-only policy and container limits in Docker."""

    def test_read_only_translation(self):
        """Reject any command that would modify the database or execute a script."""
        rejected = ("db.c.insertOne({x:1})",
                    "db.c.updateMany({},{$set:{x:1}})",
                    "db.c.deleteMany({})",
                    "db.c.drop()",
                    "db.c.aggregate([{$out:'other'}])",
                    "db.c.aggregate([{$merge:'other'}])",
                    "db.c.aggregate([{$lookup:{from:'c',pipeline:[{$out:'other'}],as:'rows'}}])",
                    "db.c.find({x:makeValue()})",
                    "db.c.find({$where:'return true'})",
                    "db.c.aggregate([{$project:{x:{$function:{body:'function(){return 1;}',args:[],lang:'js'}}}}])",)
        for source in rejected:
            with self.subTest(source=source), self.assertRaises(ValueError):
                read_command(source, analyze_query(source))
        for source in ("db.c.find({x:{$eq:{$where:'data'}}})",
                       "db.c.aggregate([{$project:{x:{$literal:{$function:1}}}}])"):
            with self.subTest(source=source):
                read_command(source, analyze_query(source))

    def test_runtime_rejects_unknown_methods_and_modifiers(self):
        """Never execute a command that would modify the database or execute a script."""
        db = MagicMock()
        for command in (ReadCommand("c", "deleteMany", [{}], ()), ReadCommand("c", "find", [{}], (("unknown", 1),)),
                        ReadCommand("c", "aggregate", [[]], (("limit", 1),))):
            with self.subTest(command=command), self.assertRaises(UnsupportedCase):
                query_rows(db, command)
        db.__getitem__.assert_not_called()

    def test_cursor_deadline_and_failure_cleanup(self):
        """Apply the query timeout to the cursor and close it on failure."""
        for method in ("find", "aggregate"):
            with self.subTest(method=method):
                db = MagicMock()
                coll = db["c"]
                cursor = MagicMock()
                coll.find.return_value = cursor
                cursor.allow_disk_use.return_value = cursor
                coll.aggregate.return_value = cursor

                def interrupted():
                    """Simulate a cursor that produces one row and then raises a timeout."""
                    yield {"_id": 1}
                    raise ExecutionTimeout("Test timeout", code=50)

                cursor.__iter__.side_effect = interrupted
                arguments = [{}] if method == "find" else [[]]
                with patch("Comparator.runtime.live.timeout", return_value=nullcontext()) as budget:
                    with self.assertRaises(ExecutionTimeout):
                        query_rows(db, ReadCommand("c", method, arguments, ()))
                budget.assert_called_once_with(QUERY_TIMEOUT_SECONDS)
                if method == "find":
                    coll.find.assert_called_once_with({})
                    cursor.allow_disk_use.assert_called_once_with(False)
                else:
                    coll.aggregate.assert_called_once_with([], allowDiskUse=False)
                cursor.__exit__.assert_called_once()

    def test_incomplete_execution_never_produces_grade(self):
        """Retain the error status and runtime report when the student query fails to produce a result."""
        state = {"students": {"documents": 40}, "subjects": {"documents": 20}}
        rows = parse_result('[{"id":1}]', shape="rows")
        for failure, status in ((UnsupportedCase("Result exceeds row limit"), "unsupported"),
                                (ExecutionTimeout("Test timeout", code=50), "error")):
            with (self.subTest(failure=failure),
                  patch("Comparator.runtime.live.seeded_instance", side_effect=fake_instance),
                  patch("Comparator.runtime.live.database_state", return_value=state),
                  patch("Comparator.runtime.live.query_rows", side_effect=[rows, failure])):
                report = run_cases([TC01], "batch", live=True, shared=True)
            record, = report["cases"]
            self.assertEqual(record["status"], status)
            self.assertNotIn("grade", record)
            self.assertEqual(report["verdictCounts"], {})
            self.assertEqual(record["runtime"]["instances"]["reference"]["returnedRows"], 1)
            self.assertNotIn("returnedRows", record["runtime"]["instances"]["student"])

    def test_sandbox_restrictions_docker(self):
        """Check that the live runtime enforces the read-only policy and container limits in Docker."""
        if not (os.environ.get("COMPARATOR_SHARED_TEST") == "1" or os.environ.get("COMPARATOR_LIVE_TEST") == "1"):
            self.skipTest("requires Docker")

        class ReadListener(CommandListener):
            """Record the commands sent to the database for verification of the runtime limits."""

            def __init__(self):
                """Initialize the listener with an empty command list."""
                self.commands = []

            def started(self, event):
                """Record the command if it is a read operation."""
                if event.command_name in {"find", "aggregate"}:
                    self.commands.append(event.command)

            def succeeded(self, event):
                """Ignore successful commands."""
                pass

            def failed(self, event):
                """Ignore failed commands."""
                pass

        listener = ReadListener()

        def monitored_client(**options):
            """Return a MongoClient that records the commands sent to the database."""
            return MongoClient(**options, event_listeners=[listener])

        seed = """db.c.insertMany([{_id:1,x:1},{_id:2,x:2}]);
        db.many.insertMany(Array.from({length:10001},(_,i)=>({_id:i})));
        db.big.insertOne({_id:1,x:'x'.repeat(4000001)});"""
        with closing(docker.from_env()) as client:
            # Let a real query failure escape the context and verify container removal.
            with self.assertRaisesRegex(OperationFailure, r"(?i)divide by zero"):
                with patch("Comparator.runtime.mongodb.MongoClient", side_effect=monitored_client):
                    with seeded_instance(IMAGE, seed) as instance:
                        name = instance.name
                        db = instance.database
                        container = client.containers.get(name)
                        host = container.attrs["HostConfig"]
                        self.assertEqual(host["Memory"], 768 * 1024**2)
                        self.assertEqual(host["NanoCpus"], 1_000_000_000)
                        self.assertEqual(host["PidsLimit"], 256)
                        self.assertEqual(host["Tmpfs"], {"/data/db": "rw,size=512m",
                                                         "/data/configdb": "rw,size=64m"})
                        ports = container.attrs["NetworkSettings"]["Ports"]["27017/tcp"]
                        self.assertTrue(ports)
                        self.assertEqual({port["HostIp"] for port in ports}, {"127.0.0.1"})
                        self.assertIn("--noscripting", container.attrs["Config"]["Cmd"])
                        self.assertFalse(host["Privileged"])
                        self.assertEqual(db.command("connectionStatus")["authInfo"]["authenticatedUserRoles"],
                                         [{"role": "read", "db": db.name}])
                        before = list(db.c.find().sort("_id", 1))
                        self.assertEqual(before, [{"_id": 1, "x": 1}, {"_id": 2, "x": 2}])
                        writes = (lambda: db.c.insert_one({"x": 3}),
                                  lambda: db.c.update_one({"_id": 1}, {"$set": {"x": 3}}),
                                  lambda: db.c.delete_one({"_id": 1}),
                                  lambda: db.c.drop(),
                                  lambda: db.create_collection("forbidden"),
                                  lambda: db.c.create_index("x"),
                                  lambda: list(db.c.aggregate([{"$out": "forbidden"}])),
                                  lambda: list(db.c.aggregate([{"$merge": "forbidden"}])),
                                  lambda: db.client.admin["system.users"].find_one({}),)
                        for operation in writes:
                            with self.subTest(operation=operation), self.assertRaises(OperationFailure) as error:
                                operation()
                            self.assertEqual(error.exception.code, 13)
                        self.assertEqual(list(db.c.find().sort("_id", 1)), before)
                        self.assertNotIn("forbidden", db.list_collection_names())
                        scripts = (lambda: list(db.c.find({"$where": "function(){return true;}"})),
                                   lambda: list(db.c.aggregate([{"$project": {"x": {"$function": {
                                       "body": "function(){return 1;}", "args": [], "lang": "js"}}}}])),)
                        for operation in scripts:
                            with self.subTest(operation=operation), self.assertRaises(OperationFailure) as error:
                                operation()
                            self.assertRegex(str(error.exception), r"(?i)script|javascript|js engine")
                        for source in ("db.c.find({})", "db.c.aggregate([{$match:{}}])"):
                            with self.subTest(source=source):
                                command = read_command(source, analyze_query(source))
                                listener.commands.clear()
                                self.assertEqual(len(query_rows(db, command).occurrences), 2)
                                sent, = listener.commands
                                self.assertGreater(sent["maxTimeMS"], 0)
                                self.assertLessEqual(sent["maxTimeMS"], QUERY_TIMEOUT_SECONDS * 1000)
                                self.assertIs(sent["allowDiskUse"], False)
                                with patch("Comparator.runtime.live.QUERY_TIMEOUT_SECONDS", 1e-9):
                                    with self.assertRaises(PyMongoError) as timeout_error:
                                        query_rows(db, command)
                                self.assertTrue(timeout_error.exception.timeout)
                        for source in ("db.many.find({})", "db.big.find({})"):
                            with self.subTest(source=source), self.assertRaises(UnsupportedCase) as error:
                                query_rows(db, read_command(source, analyze_query(source)))
                            self.assertIsInstance(error.exception.__cause__, ResultLimitError)
                        source = "db.c.aggregate([{$project:{x:{$divide:[1,0]}}}])"
                        query_rows(db, read_command(source, analyze_query(source)))
            with self.assertRaises(NotFound):
                client.containers.get(name)

    def test_seed_failure_cleans_container_docker(self):
        """A failed trusted seed must not leave the temporary database running."""
        if not (os.environ.get("COMPARATOR_SHARED_TEST") == "1" or os.environ.get("COMPARATOR_LIVE_TEST") == "1"):
            self.skipTest("requires Docker")
        token = uuid4()
        with closing(docker.from_env()) as client:
            with patch("Comparator.runtime.mongodb.uuid4", return_value=token):
                with self.assertRaisesRegex(RuntimeError, "MongoDB seed failed"):
                    with seeded_instance(IMAGE, "throw new Error('test seed failure')"):
                        self.fail("Failed seed exposed a database handle")
            with self.assertRaises(NotFound):
                client.containers.get("comparator-" + token.hex)

if __name__ == "__main__":
    unittest.main()
