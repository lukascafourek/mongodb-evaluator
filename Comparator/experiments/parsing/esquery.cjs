// Compare the results of a global selector with a local selector and a manual walk of the receiver chain.
const fs = require("node:fs");
const path = require("node:path");
const acorn = require(require.resolve("acorn", { paths: [path.resolve(process.argv[2], "Comparator")] }));
const esquery = require("esquery");
const selector = esquery.parse('CallExpression[optional=false][callee.type="MemberExpression"][callee.computed=false][callee.optional=false][callee.property.type="Identifier"]');
const totals = { matched: 0, differed: 0, rejected: 0, perNodeDiffered: 0 };
for (const [id, source] of Object.entries(JSON.parse(fs.readFileSync(0, "utf8")))) {
  let ast;
  try {
    ast = acorn.parse(source, {ecmaVersion: 2022, preserveParens: true});
  }
  catch (e) {
    if (!(e instanceof SyntaxError)) {
      throw e;
    }
    if (!id.startsWith("@")) {
      totals.rejected++;
    }
    continue;
  }
  // Follow only the receiver of each call, excluding calls inside arguments.
  function chain(test) {
    const result = [];
    let node = ast.body.length === 1 && ast.body[0].expression;
    while (node && test(node)) {
      result.push(node);
      node = node.callee.object;
    }
    return result;
  }
  const expected = chain(n => n.type === "CallExpression" && !n.optional &&
      n.callee.type === "MemberExpression" && !n.callee.optional && !n.callee.computed &&
      n.callee.property.type === "Identifier");
  // Compare the results of the global selector with the manual walk of the receiver chain.
  const hits = esquery.match(ast, selector);
  const same = nodes => nodes.length === expected.length && nodes.every((n,i) => n === expected[i]);
  if (!id.startsWith("@")) {
    totals[same(hits) ? "matched" : "differed"]++;
    if (!same(chain(n => esquery.matches(n, selector)))) {
      totals.perNodeDiffered++;
    }
  } else if (id === "@nested_call") {
    console.log(id, hits.map(n => n.callee.property.name), expected.map(n => n.callee.property.name));
  }
}
console.log(totals);
