"""Unit tests for restricted MongoDB query structure analysis."""
import unittest
from subprocess import run
from unittest.mock import patch
from Comparator.parsing.queries import analyze_queries, analyze_query

class QueryParserTests(unittest.TestCase):
    """Check structural query analysis and unsupported syntax."""

    def test_pair_shares_process_and_isolates_diagnostics(self):
        """A malformed or oversized source must not corrupt the other source's analysis."""
        valid = "// 🧪\ndb.c.find({})"
        for invalid, limit, status in [("db.c.find({", 100, "parse_error"), ("x" * 101, 100, "resource_limit")]:
            with self.subTest(status=status), patch("Comparator.parsing.queries.run", wraps=run) as launch:
                bad, good = analyze_queries((invalid, valid), max_bytes=limit)
                launch.assert_called_once()
                self.assertEqual(bad.parse_status, status)
                self.assertTrue(good.structural_complete)
                span = good.commands[0].span
                self.assertEqual(valid.encode()[span.start_byte:span.end_byte], b"db.c.find({})")

    def test_direct_apis(self):
        """Recognize supported direct MongoDB API calls."""
        for api, args in [('find', '{}'), ('findOne', '{x:1}'), ('countDocuments', '{x:1}'), ('aggregate', '[]')]:
            with self.subTest(api=api):
                r = analyze_query(f'db.students.{api}({args});')
                self.assertTrue(r.structural_complete)
                self.assertEqual((r.collection, r.api), ('students', api))
                self.assertIs(r.command_presence(api), True)
                self.assertFalse(r.lineage_complete)

    def test_single_document_limit_must_be_final(self):
        """A single-document limit is only valid if it is the last stage of a pipeline."""
        group = '{$group:{_id:"$course"}}'
        sources = ('db.c.aggregate([' + group + ',{$limit:1}])', 'db.c.aggregate([{$limit:1},' + group + '])',
                   'db.c.aggregate([{$skip:1},{$limit:1}])')
        self.assertEqual([query.final_single_limit for query in analyze_queries(sources)], [True, False, False])

    def test_command_policy_uses_stages_not_text(self):
        """Ignore operator names inside comments, strings, and expressions."""
        r = analyze_query('/* $group */ db.c.aggregate([{$match:{x:"$group", y:/group/}},{$project:{z:"$sort"}}]);')
        self.assertTrue(r.structural_complete)
        self.assertIs(r.command_presence('$group'), False)
        self.assertIs(r.command_presence('$sort'), False)
        self.assertIs(r.command_presence('$project'), True)
        r = analyze_query('db.c.aggregate([{$unwind:"$a"},{"$group":{_id:"$x",n:{$sum:1}}}]);')
        self.assertIs(r.command_presence('$group'), True)
        self.assertIs(r.command_presence('$sum'), True)
        self.assertNotIn('$sum', [stage.name for stage in r.commands])

    def test_nested_operator_contexts(self):
        """Inspect operator positions and retain unknown facts in unsupported grammars."""
        for source, name, expected in [("db.c.find({$and:[{$where:'true'}]})", "$where", True),
                                       ("db.c.find({a:{$eq:{$where:'data'}}})", "$where", False),
                                       ("db.c.aggregate([{$project:{x:{$literal:{$sum:1}}}}])", "$sum", False),
                                       ("db.c.aggregate([{$project:{x:{$function:{body:'f',args:[],lang:'js'}}}}])",
                                        "$function", True),
                                       ("db.c.aggregate([{$project:{x:{$unknown:{nested:1}}}}])", "$sum", None),]:
            with self.subTest(source=source):
                self.assertIs(analyze_query(source).command_presence(name), expected)

    def test_specification_expression_operands(self):
        """Check which positional operands may contribute nested operator evidence."""
        expressions = ["{$pow:[{$sum:[1,2]},2]}", "{$abs:{$literal:{$sum:1}}}",
                       "{$unknown:{$sum:1}}", "{$sortArray:{input:[],sortBy:{$sum:1}}}"]
        sources = ["db.c.aggregate([{$project:{x:" + expr + "}}])" for expr in expressions]
        for result, expected in zip(analyze_queries(sources), [True, False, None, False], strict=True):
            self.assertIs(result.command_presence("$sum"), expected)

    def test_named_expression_arguments(self):
        """Distinguish expression operands from variable names and sort keys."""
        cases = [("{$map:{input:[],as:'item',in:{$sum:'$$item'}}}", True),
                 ("{$map:{input:{$literal:{$sum:1}},as:'sum',in:'$$sum'}}", False),
                 ("{$filter:{input:[],cond:{$gt:[{$sum:'$$this'},1]}}}", True),
                 ("{$sortArray:{input:{$sum:1},sortBy:1}}", True),
                 ("{$sortArray:{input:[],sortBy:{$sum:1}}}", False),
                 ("{$let:{vars:{v:{$sum:[1,2]}},in:'$$v'}}", True),
                 ("{$let:{vars:{v:{$literal:{$sum:1}}},in:'$$v'}}", False),
                 ("{$let:{vars:[],in:1}}", None),
                 ("{$cond:[true,{$sum:1},0]}", True),
                 ("{$cond:{if:true,then:{$sum:1},else:0}}", True),
                 ("{$dateFromString:{dateString:'2024-01-01',onError:{$sum:1}}}", True),
                 ("{$trim:{input:{$literal:{$sum:1}}}}", False),
                 ("{$firstN:{n:2,input:{$unknown:1}}}", None),
                 ("{$map:{input:[]}}", None),
                 ("{$map:{input:[],in:1,unexpected:1}}", None),
                 ("{$filter:{input:[],cond:true,as:{$sum:1}}}", None),]
        sources = ["db.c.aggregate([{$project:{x:" + expr + "}}])" for expr, _ in cases]
        for result, (expr, expected) in zip(analyze_queries(sources), cases, strict=True):
            with self.subTest(expr=expr):
                self.assertIs(result.command_presence("$sum"), expected)

    def test_mql_ast_candidate_regressions(self):
        """Preserve operator evidence for cases that exposed gaps in alternative MQL ASTs."""
        examples = [("db.c.aggregate([{$match:{$or:[{a:1,b:2}]}}])", "$where", False, True),
                    ("db.c.find({$or:[{a:1,$where:'true'}]})", "$where", True, True),
                    ("db.c.aggregate([{$match:{meta:{name:'Ada',active:true}}}])", "$where", False, True),
                    ("db.c.aggregate([{$project:{x:{$literal:{$sum:1}}}}])", "$sum", False, True),
                    ("db.c.aggregate([{$project:{x:{$sum:[1,2]}}}])", "$sum", True, True),
                    ("db.c.aggregate([{$lookup:{from:'c',pipeline:[{$group:{_id:null,n:{$sum:1}}}],as:'x'}}])",
                     "$sum", True, True),]
        for source, operator, expected, complete in examples:
            with self.subTest(source=source):
                analysis = analyze_query(source)
                self.assertEqual(analysis.parse_status, "parsed")
                self.assertIs(analysis.structural_complete, complete)
                self.assertIs(analysis.command_presence(operator), expected)

    def test_sort_fields_and_directions(self):
        """Preserve each sort, compound key priority and unsupported metadata directions."""
        result = analyze_query("db.c.aggregate([{$sort:{z:-1,'a.b':1}},{$sort:{x:1}}])")
        self.assertEqual([sort.fields for sort in result.sorts], [(("z", -1), ("a.b", 1)), (("x", 1),)])
        self.assertEqual(analyze_query("db.c.find().sort({z:-1})").sorts[0].fields, (("z", -1),))
        self.assertIsNone(analyze_query("db.c.find().sort({x:{$meta:'textScore'}})").sorts[0].fields)

    def test_shell_property_order(self):
        """Use the original source order of sort keys, not the numeric or lexical order of property names."""
        source = ("db.c.find({}).sort({z:1,'10':1,'2':-1,'01':1,'4294967295':1,"
                  "'4294967294':-1,'0':1,'-0':1,'1.0':1,'1e0':1,'٢':1,a:-1})")
        result = analyze_query(source)
        self.assertTrue(result.structural_complete)
        expected = (("0", 1), ("2", -1), ("10", 1), ("4294967294", -1), ("z", 1), ("01", 1),
                    ("4294967295", 1), ("-0", 1), ("1.0", 1), ("1e0", 1), ("٢", 1), ("a", -1))
        self.assertEqual(result.sorts[0].fields, expected)
        node = result.argument_nodes[-1][1][0]
        self.assertEqual([p["key"].get("name", p["key"].get("value")) for p in node["properties"]][:3],
                         ["z", "10", "2"])
        self.assertEqual(source.encode()[result.sorts[0].span.start_byte:result.sorts[0].span.end_byte],
                         source.encode())
        aggregate = analyze_query("db.c.aggregate([{$sort:{z:1,10:1,0x2:-1,1e0:1}}])")
        self.assertTrue(aggregate.structural_complete)
        self.assertEqual(aggregate.sorts[0].fields, (("1", 1), ("2", -1), ("10", 1), ("z", 1)))
        for query in ("db.c.find({2:1,'2':2})", "db.c.find({0x2:1,2:2})",
                      "db.c.find({nested:{1e0:1,'1':2}})", "db.c.find({'__proto__':{}})"):
            with self.subTest(query=query):
                self.assertFalse(analyze_query(query).structural_complete)

    def test_windows_preserve_source_sequence(self):
        """Keep literal window operations in their original order."""
        r = analyze_query('db.c.find({}).sort({a:-1}).limit(5).skip(2).limit(3)')
        self.assertTrue(r.structural_complete)
        self.assertEqual([(w.name,w.value) for w in r.windows], [('limit',5),('skip',2),('limit',3)])
        r = analyze_query('db.c.aggregate([{$skip:1},{$limit:2}])')
        self.assertEqual([(w.name,w.value) for w in r.windows], [('$skip',1),('$limit',2)])

    def test_unknown_window_does_not_become_zero(self):
        """Reject unknown or invalid window values instead of guessing."""
        for q in ['db.c.find({}).limit(n)', 'db.c.find({}).skip(-1)', 'db.c.aggregate([{$limit:0}])',
                  'db.c.find({}).limit(9007199254740993)', 'db.c.find({}).limit(1e99999999)']:
            with self.subTest(q=q):
                r = analyze_query(q)
                self.assertFalse(r.structural_complete)
                self.assertEqual(r.windows, ())
                self.assertIsNone(r.command_presence('$group'))

    def test_literals_comments_regex_and_bson_constructors(self):
        """Accept the supported literal forms and BSON constructors."""
        q = ('db.c.find({a:ObjectId("507f1f77bcf86cd799439011"), b:ISODate("2024-01-01"), c:NumberInt(-1), '
             'd:NumberLong("12"), e:NumberDecimal("0.1"), f:/a[,{}]b/i, g:true, h:null, i:[1, /* comma , */ 2]})')
        self.assertTrue(analyze_query(q).structural_complete)

    def test_selected_read_stages_and_distinct(self):
        """Recognize supported read stages and distinct calls, but not unknown stages."""
        result = analyze_query("""db.c.aggregate([
        {$lookup:{from:'subjects',localField:'code',foreignField:'id',as:'subject'}},
        {$set:{first:{$slice:['$subject',1]}}}, {$count:'count'}])""")
        self.assertTrue(result.structural_complete)
        self.assertEqual([c.name for c in result.commands], ['aggregate', '$lookup', '$set', '$count'])
        self.assertTrue(analyze_query("db.c.distinct('name',{grade:1})").structural_complete)
        self.assertFalse(analyze_query("db.c.distinct(field)").structural_complete)
        nested = analyze_query("db.c.aggregate([{$lookup:{from:'c',pipeline:[{$group:{_id:1}}],as:'x'}}])")
        self.assertTrue(nested.command_presence('$group'))
        self.assertEqual(nested.commands[-1].pipeline_path, (0, '$lookup', 'pipeline'))

    def test_nested_pipeline_scopes(self):
        """Track repeated stages by branch and keep nested modifiers out of outer result facts."""
        from Comparator.parsing.read_commands import read_command
        source = """db.c.aggregate([{$facet:{a:[{$unionWith:{coll:'c',pipeline:[
            {$group:{_id:null,n:{$sum:1}}},{$limit:2}]}}],b:[{$sort:{x:1}}]}},
            {$group:{_id:null}},{$skip:1}])"""
        result = analyze_query(source)
        self.assertTrue(result.structural_complete)
        inner = (0, "$facet", "a", 0, "$unionWith", "pipeline")
        self.assertEqual([c.pipeline_path for c in result.commands if c.name == "$group"], [inner, ()])
        self.assertEqual(result.operators[0].pipeline_path, inner)
        self.assertEqual(result.sorts, ())
        self.assertEqual([w.name for w in result.windows], ["$skip"])
        for query in (source, "db.c.aggregate([{$lookup:{from:'c',pipeline:[],as:'x'}}])",
                      "db.c.aggregate([{$unionWith:'c'}])"):
            analysis = analyze_query(query)
            self.assertTrue(analysis.structural_complete)
            with self.assertRaises(ValueError):
                read_command(query, analysis)

    def test_nested_pipeline_operands(self):
        """Opaque literals do not contribute stages, and incomplete branches cannot prove absence."""
        result = analyze_query("db.c.aggregate([{$lookup:{from:'c',as:'x',let:{n:{$sum:1}},pipeline:"
                               "[{$project:{x:{$literal:{$group:1}}}}]}}])")
        self.assertIs(result.command_presence("$group"), False)
        self.assertIs(result.command_presence("$sum"), True)
        result = analyze_query("db.c.aggregate([{$facet:{a:[{$match:{}}],b:{}}}])")
        self.assertIs(result.command_presence("$match"), True)
        self.assertIsNone(result.command_presence("$group"))

    def test_helper_is_unsupported_not_parse_error(self):
        """Treat valid helper code as outside the supported query subset."""
        r = analyze_query('function stages(){ return [{$group:{_id:null}}]; } db.c.aggregate([...stages()]);')
        self.assertEqual(r.parse_status, 'parsed')
        self.assertFalse(r.structural_complete)
        self.assertIsNone(r.command_presence('$group'))

    def test_partial_pipeline_does_not_prove_absence(self):
        """Preserve known stages without claiming incomplete stages are absent."""
        r = analyze_query('db.c.aggregate([{$match:{x:1}}, ...stages()])')
        self.assertEqual(r.parse_status, 'parsed')
        self.assertIs(r.command_presence('$match'), True)
        self.assertIsNone(r.command_presence('$group'))

    def test_dynamic_or_conditional_calls_are_not_proven(self):
        """Leave dynamic and conditional query structures unresolved."""
        for q in ['if (flag) db.c.find({});', 'db[name].find({})', 'db.c[method]({})',
                  'db?.c.find({})', 'db.c.find?.({})', 'const db=other; db.c.find({})',
                  '(() => db.c.find({}))()', 'db.c.find({x:dangerous()})']:
            with self.subTest(q=q):
                r = analyze_query(q)
                self.assertFalse(r.structural_complete)
                self.assertIsNone(r.command_presence('$group'))

    def test_unsupported_stage_and_chain(self):
        """Mark unsupported aggregation stages and cursor methods incomplete."""
        for q in ['db.c.aggregate([{$lookup:{from:"x"}}])', 'db.c.find({}).toArray()', 'db.c.findOne({}).limit(1)']:
            with self.subTest(q=q):
                self.assertFalse(analyze_query(q).structural_complete)

    def test_object_ambiguities_and_sparse_arrays(self):
        """Reject ambiguous object properties and sparse arrays."""
        for q in ['db.c.aggregate([{$match:{},$match:{}}])', 'db.c.find({__proto__:{x:1}})',
                  'db.c.aggregate([,{$match:{}}])', 'db.c.find({x:[1,,2]})',
                  'db.c.find({[name]:1})', 'db.c.find({get x(){return 1}})']:
            with self.subTest(q=q):
                self.assertFalse(analyze_query(q).structural_complete)
        self.assertTrue(analyze_query('db.c.find({x:[1,2,]})').structural_complete)
        self.assertTrue(analyze_query("db.c.aggregate([{'$match':{}},])").structural_complete)

    def test_literal_depth_boundary(self):
        # The filter document adds one level above the array.
        """Check the deepest accepted literal and the first rejected level."""
        for leaf in ("1", "[]", "{}"):
            sources = ["db.c.find({v:" + "[" * n + leaf + "]" * n + "})" for n in (99, 100)]
            allowed, too_deep = analyze_queries(sources)
            self.assertTrue(allowed.structural_complete)
            self.assertFalse(too_deep.structural_complete)

    def test_parse_error_and_missing_tokens(self):
        """Report grammar errors with source locations."""
        for q in ['db.c.find({', 'db.c.aggregate([{$match:{}}]']:
            with self.subTest(q=q):
                r = analyze_query(q)
                self.assertEqual(r.parse_status, 'parse_error')
                self.assertTrue(r.error_spans)
                self.assertIsNone(r.command_presence('find'))

    def test_utf8_spans_and_resource_limit(self):
        """Use UTF-8 byte spans and enforce the source-size limit."""
        q = '// 🧪 příklad\ndb.c.aggregate([{$match:{x:"ž"}},{$group:{_id:null}}])'
        r = analyze_query(q)
        command = next(c for c in r.commands if c.name == '$group')
        self.assertEqual(q.encode()[command.span.start_byte:command.span.end_byte], b'{$group:{_id:null}}')
        self.assertEqual(analyze_query(q, max_bytes=8).parse_status, 'resource_limit')
        invalid = "// 🧪 příklad\ndb.c.find({x: })"
        error, = analyze_query(invalid).error_spans
        self.assertEqual(invalid.encode()[error.start_byte:error.end_byte], b"}")

if __name__ == '__main__':
    unittest.main()
