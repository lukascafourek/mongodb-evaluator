"""Test the translation of shell queries into command objects."""
import math
import os
import unittest
from unittest.mock import patch
from bson import BSON
from Comparator.evaluation.adapters.basic_tests import inspect_query
from Comparator.parsing.read_commands import read_command
from Comparator.evaluation.model import UnsupportedCase
from Comparator.parsing.results import parse_result, ResultParseError
from Comparator.runtime.mongodb import IMAGE, seeded_instance
from Comparator.runtime.live import query_rows
from Comparator.tests.runtime.fixtures import TC01

class TranslationTests(unittest.TestCase):
    """Verify that the translation of shell queries into command objects is correct."""

    def test_literal_stage_helper_does_not_prove_lineage(self):
        """Translate literal stages but do not assume that they are the only stages in the pipeline."""
        for result, call in [('{$project:{n:1}}', 'stage()'), ('[{$project:{n:1}}]', '...stage()')]:
            source = "function stage(){return " + result + ";} db.x.aggregate([" + call + "])"
            query = inspect_query(source, "student")
            self.assertFalse(query.lineage_complete)
            self.assertEqual(read_command(source, query).arguments, [[{"$project": {"n": 1}}]])
        for body in ["return other()", "let x = 1; return {$project:{x:1}}", "return {$out:'y'}"]:
            with self.subTest(body=body), self.assertRaises(UnsupportedCase):
                inspect_query("function stage(){" + body + "} db.x.aggregate([stage()])", "student")

    def test_distinct_values_do_not_relax_document_rows(self):
        """Accept distinct values but do not assume that they are the only rows in the result set."""
        source = "db.x.distinct('name', {active:true})"
        command = read_command(source, inspect_query(source, "student"))
        self.assertEqual(command.arguments, ["name", {"active": True}])
        self.assertEqual(parse_result('["A"]', shape="values").occurrences[0].data, "A")
        with self.assertRaises(ResultParseError):
            parse_result('["A"]', shape="rows")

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

if __name__ == "__main__":
    unittest.main()
