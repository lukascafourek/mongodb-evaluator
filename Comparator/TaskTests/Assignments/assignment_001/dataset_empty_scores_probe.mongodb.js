// Automatically applied by the TaskTests runner for TT1_053 and TT1_054.
// The runner starts from dataset.mongodb.js in a disposable database and
// reloads that baseline after each probe, before checking ordinary .out files.
// This script deliberately updates test data; do not run it against production
// data or while regenerating the standard TaskTests fixtures.
//
// Keep two active students with nonempty scores. The reference filters out
// all other empty-score students; the two student variants still admit them.
// After the required skip and limit, their visible document sets diverge.
db.students.updateMany(
  {
    status: "active",
    username: { $nin: ["kralj", "svobodap"] }
  },
  { $set: { scores: [] } }
);
