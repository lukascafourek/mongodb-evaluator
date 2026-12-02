// Compare the candidate parser with historical BSON bytes on project and edge inputs.
const { readFileSync } = require("node:fs");
const { serialize } = require("bson");
const { parse, terminateWorker } = require("@mongodb-js/shell-bson-parser");

// Parse the input records, run the parser, and compare the results to the expected BSON bytes.
async function run() {
  const records = JSON.parse(readFileSync(0, "utf8"));
  let matched = 0;
  let total = 0;
  let edgeMatched = 0;
  let edgeTotal = 0;
  for (const record of records) {
    let actual;
    try {
      const value = await parse(record.literal, { mode: "strict", allowComments: true });
      // Compare BSON bytes to retain type and field-order distinctions.
      actual = Buffer.from(serialize({ v: value })).toString("hex");
    } catch (error) {
      // A null expectation or result denotes a rejected input.
      actual = null;
      if (record.case !== "@edge") {
        console.error(record.case, record.literal, error.message);
      }
    }
    if (record.case === "@edge") {
      edgeTotal++;
      if (actual === record.expected) {
        edgeMatched++;
      }
      console.log(JSON.stringify({ ...record, actual }));
    } else {
      total++;
      if (actual === record.expected) {
        matched++;
      } else {
        console.error("Difference", record.case, record.method, record.literal);
      }
    }
  }
  console.log({ matched, total, edgeMatched, edgeDifferent: edgeTotal - edgeMatched, edgeTotal });
  if (matched !== total || total !== 183) {
    process.exitCode = 1;
  }
}

run().catch(error => {
  console.error(error);
  process.exitCode = 1;
}).finally(terminateWorker);
