// Student query for this case.
// Case type: array projection flaw
// Explanation: The student finds the correct subject but slices one nested assessment array.

db.subjects.aggregate([
  { $match: { courseCode: "CTU-MDB-201" } },
  {
    $set: {
      tags: { $slice: ["$tags", 1] },
      "assessment.components": { $slice: ["$assessment.components", 2] }
    }
  }
]);

// Tests2 variant B: truncated the first available array to create/keep a nested-array partial issue
