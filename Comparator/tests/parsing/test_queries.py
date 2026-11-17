"""Unit tests for restricted MongoDB query structure analysis."""
import unittest
from Comparator.parsing.queries import analyze_query

class QueryParserTests(unittest.TestCase):
    """Check structural query analysis and unsupported syntax."""
    def test_direct_apis(self):
        """Recognize supported direct MongoDB API calls."""
        for api, args in [('find', '{}'), ('findOne', '{x:1}'), ('countDocuments', '{x:1}'), ('aggregate', '[]')]:
            with self.subTest(api=api):
                r = analyze_query(f'db.students.{api}({args});')
                self.assertTrue(r.structural_complete)
                self.assertEqual((r.collection, r.api), ('students', api))
                self.assertIs(r.command_presence(api), True)
                self.assertFalse(r.lineage_complete)

    def test_command_policy_uses_stages_not_text(self):
        """Ignore operator names inside comments, strings, and expressions."""
        r = analyze_query('/* $group */ db.c.aggregate([{$match:{x:"$group", y:/group/}},{$project:{z:"$sort"}}]);')
        self.assertTrue(r.structural_complete)
        self.assertIs(r.command_presence('$group'), False)
        self.assertIs(r.command_presence('$sort'), False)
        self.assertIs(r.command_presence('$project'), True)
        r = analyze_query('db.c.aggregate([{$unwind:"$a"},{"$group":{_id:"$x",n:{$sum:1}}}]);')
        self.assertIs(r.command_presence('$group'), True)
        self.assertIs(r.command_presence('$sum'), False)  # Expression is not a stage.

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
        q = '// příklad\ndb.c.aggregate([{$match:{x:"ž"}},{$group:{_id:null}}])'
        r = analyze_query(q)
        command = next(c for c in r.commands if c.name == '$group')
        self.assertEqual(q.encode()[command.span.start_byte:command.span.end_byte], b'{$group:{_id:null}}')
        self.assertEqual(analyze_query(q, max_bytes=8).parse_status, 'resource_limit')

if __name__ == '__main__':
    unittest.main()
