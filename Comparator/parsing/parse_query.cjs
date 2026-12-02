// Parse JavaScript source code into an AST and report the result as JSON.
const { parse } = require("acorn");
const { readFileSync } = require("node:fs");

// Utility function to extract the property names and their indices from an object expression node.
function propertyEntries(node) {
  const indices = Object.create(null);
  for (const [index, prop] of node.properties.entries()) {
    if (prop.type !== "Property" || prop.kind !== "init" || prop.computed || prop.method || prop.shorthand) {
      return null;
    }
    const key = prop.key;
    let name;
    if (key.type === "Identifier") {
      name = key.name;
    } else if (key.type === "Literal" && (typeof key.value === "string" || Number.isFinite(key.value))) {
      name = String(key.value);
    } else {
      return null;
    }
    // Do not silently overwrite duplicate keys or accept prototype setters.
    if (name === "__proto__" || Object.hasOwn(indices, name)) {
      return null;
    }
    indices[name] = index;
  }
  return Object.entries(indices);
}

function parseSource(source) {
  // Acorn indexes UTF-16 code units, the comparator reports offsets in UTF-8 bytes.
  const bytes = new Uint32Array(source.length + 1);
  let offset = 0;
  for (const character of source) {
    if (character.length === 2) {
      bytes[offset + 1] = bytes[offset];
    }
    bytes[offset + character.length] = bytes[offset] + Buffer.byteLength(character);
    offset += character.length;
  }
  try {
    const tree = parse(source, { ecmaVersion: 2022, preserveParens: true });
    const output = JSON.stringify({ tree }, (key, value) => {
      if ((key === "start" || key === "end") && typeof value === "number") {
        return bytes[value];
      }
      if (value && value.type === "ObjectExpression") {
        return { ...value, _property_entries: propertyEntries(value) };
      }
      // BigInt values are not supported in JSON, so we return null for them.
      return typeof value === "bigint" ? null : value;
    });
    return output;
  } catch (error) {
    if (error instanceof SyntaxError) {
      const width = source.codePointAt(error.pos) > 0xffff ? 2 : 1;
      const end = Math.min(source.length, Math.max(error.raisedAt, error.pos + width));
      return JSON.stringify({ error: [bytes[error.pos], bytes[end]] });
    } else if (error instanceof RangeError) {
      return JSON.stringify({ limit: true });
    } else {
      throw error;
    }
  }
}

for (const source of JSON.parse(readFileSync(0, "utf8"))) {
  process.stdout.write(parseSource(source) + "\n");
}
