// Tree-sitter supplies scalar expressions from the inspected query, in source order.
const { readFileSync } = require("node:fs");
const { parseExpressionAt } = require("acorn");
const { parse, terminateWorker } = require("@mongodb-js/shell-bson-parser");
const { BSONRegExp, EJSON } = require("bson");

async function decode(leaves) {
  const constructors = [];
  const positions = [];
  const values = leaves.map(([name, source], index) => {
    // The shell parser uses ES6. Acorn also reads modern numeric separators and regex flags.
    const node = parseExpressionAt(source, 0, { ecmaVersion: 2022 });
    if (node.end !== source.length) throw Error("Expected one scalar");
    let value;
    if (node.type === "Literal") value = node.value;
    else if (node.type === "UnaryExpression" && ["+", "-"].includes(node.operator) &&
             node.argument.type === "Literal" && typeof node.argument.value === "number")
      value = node.operator === "-" ? -node.argument.value : node.argument.value;
    else throw Error("Expected a literal argument");
    if (typeof value === "number" && (!Number.isFinite(value) ||
        (Number.isInteger(value) && !Number.isSafeInteger(value))))
      throw Error("Number outside supported range");
    if (name) {
      if (!["number", "string"].includes(typeof value) ||
          (["ObjectId", "ISODate"].includes(name) && typeof value !== "string"))
        throw Error("Unsupported BSON constructor argument");
      if (name === "NumberInt" || name === "NumberLong") {
        // The shell constructors can wrap overflowing values instead of rejecting them.
        if (!/^[+-]?\d+$/.test(String(value))) throw Error("Expected an integer");
        const integer = BigInt(value);
        if (BigInt.asIntN(name === "NumberInt" ? 32 : 64, integer) !== integer)
          throw Error("Integer outside BSON range");
      }
      // PyMongo validates calendar dates strictly, including leap days.
      if (name === "ISODate")
        return { $date: /^\d{4}-\d{2}-\d{2}$/.test(value) ? value + "T00:00:00Z" : value };
      positions.push(index);
      constructors.push(name + "(" + JSON.stringify(name === "NumberDecimal" ? String(value) : value) + ")");
      return null;
    }
    if (value instanceof RegExp) {
      if (/[^ims]/.test(value.flags)) throw Error("Unsupported BSON regex flags");
      return EJSON.serialize(new BSONRegExp(value.source, value.flags));
    }
    if (value !== null && !["string", "boolean", "number"].includes(typeof value))
      throw Error("Unsupported scalar");
    return value;
  });
  if (constructors.length) {
    const typed = await parse("[" + constructors.join(",") + "]");
    typed.forEach((value, i) => { values[positions[i]] = EJSON.serialize(value, { relaxed: false }); });
  }
  return values;
}

decode(JSON.parse(readFileSync(0, "utf8")))
  .then(values => process.stdout.write(JSON.stringify(values)))
  .catch(error => { process.stderr.write(error.message); process.exitCode = 1; })
  .finally(() => terminateWorker());
