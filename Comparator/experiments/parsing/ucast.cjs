// Check that parsing a single branch of an $or operator produces the same tree as parsing the filter directly.
const { MongoQueryParser, allParsingInstructions } = require("@ucast/mongo");
const assert = require("node:assert/strict");
const parser = new MongoQueryParser(allParsingInstructions);
const filter = { a: 1, b: 2 };
const singleBranch = parser.parse({ $or: [filter] });
console.log(JSON.stringify(singleBranch, null, 2));
// Equal trees show that the original operator cannot be recovered from this representation.
assert.deepEqual(singleBranch, parser.parse(filter));
