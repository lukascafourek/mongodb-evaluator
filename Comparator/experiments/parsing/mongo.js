// Use a unique temporary collection in the disposable MongoDB container.
const check = require("node:assert/strict");
const probe = db.getCollection("parser_probe_" + new ObjectId().toHexString());
// Cover integer boundaries, signed zero, explicit BSON types and numeric field names.
const inputs = [
  ["min", -2147483648, "int"], ["max", 2147483647, "int"],
  ["over", 2147483648, "double"], ["under", -2147483649, "double"],
  ["negativeZero", -0, "double"], ["fraction", 1.25, "double"],
  ["explicitLong", NumberLong("2147483648"), "long"], ["explicitInt", NumberInt("4"), "int"],
  ["decimal", NumberDecimal("1.2300"), "decimal"], ["object", {"10": 1, "2": 2}, "object"]
];
print("mongosh", version(), "MongoDB", db.version());
try {
  probe.insertMany(inputs.map(([_id, value]) => ({_id, value})));
  // Ask MongoDB to report the BSON type of each stored value, and compare to the expected type.
  const rows = probe.aggregate([{$project: {type: {$type: "$value"}, value: 1}}]).toArray();
  check.deepEqual(inputs.length, rows.length);
  const types = new Map(inputs.map(([id, , type]) => [id, type]));
  for (const row of rows) {
    check.deepEqual(types.get(row._id), row.type, row._id);
    print(row._id, row.type);
  }
  check(Object.is(rows.find(row => row._id === "negativeZero").value, -0));
  // Convert the object to an array of key-value pairs, and check that the order of the keys is preserved.
  const [object] = probe.aggregate([
    {$match: {_id: "object"}}, {$project: {pairs: {$objectToArray: "$value"}}}
  ]).toArray();
  const keys = object.pairs.map(pair => pair.k);
  check.equal(keys.join(","), "2,10");
  print("Stored field order:", keys.join(", "));
  // Make sort priority observable: the two keys would produce different orders.
  probe.insertMany([
    {_id: "sort-a", "2": 2, "10": 2},
    {_id: "sort-b", "2": 1, "10": 0},
    {_id: "sort-c", "2": 2, "10": 1}
  ]);
  const filter = {_id: {$in: ["sort-a", "sort-b", "sort-c"]}};
  const cursorOrder = probe.find(filter).sort({"10": 1, "2": -1}).toArray().map(row => row._id);
  const pipelineOrder = probe.aggregate([
    {$match: filter}, {$sort: {"10": 1, "2": -1}}
  ]).toArray().map(row => row._id);
  // Compare the order of the results from the cursor and aggregation pipeline.
  const expectedOrder = JSON.stringify(["sort-c", "sort-a", "sort-b"]);
  check.equal(JSON.stringify(cursorOrder), expectedOrder);
  check.equal(JSON.stringify(pipelineOrder), expectedOrder);
  print("Compound sort order:", cursorOrder.join(", "));
} finally {
  probe.drop();
}
