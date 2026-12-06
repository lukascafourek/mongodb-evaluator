"""Test the live runtime in a sandboxed Docker container."""
from contextlib import closing, nullcontext
import os
import unittest
from unittest.mock import MagicMock, patch
from uuid import uuid4
import docker
from docker.errors import NotFound
from pymongo import MongoClient
from pymongo.errors import ExecutionTimeout, OperationFailure, PyMongoError
from pymongo.monitoring import CommandListener
from Comparator.evaluation.run_report import run_cases
from Comparator.parsing.read_commands import ReadCommand, read_command
from Comparator.parsing.queries import analyze_query
from Comparator.parsing.results import ResultLimitError, parse_result
from Comparator.evaluation.model import UnsupportedCase
from Comparator.runtime.mongodb import IMAGE, seeded_instance
from Comparator.runtime.live import QUERY_TIMEOUT_SECONDS, query_rows
from Comparator.tests.runtime.fixtures import TC01, fake_instance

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
