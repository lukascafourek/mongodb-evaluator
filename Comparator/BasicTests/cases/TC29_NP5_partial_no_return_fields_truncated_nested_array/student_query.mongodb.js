// Student query for this case.
// Case type: array projection flaw
// Explanation: The student finds the correct subject but slices one nested assessment array.

db.subjects.aggregate([
  { $match: { courseCode: "CTU-MDB-201" } },
  { $set: { "assessment.components": { $slice: ["$assessment.components", 2] } } }
]);
