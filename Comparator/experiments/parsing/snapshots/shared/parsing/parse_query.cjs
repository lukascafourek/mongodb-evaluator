const { parse } = require("acorn");
const { readFileSync } = require("node:fs");

// Parse JavaScript source code into an AST and report the result as JSON.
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
