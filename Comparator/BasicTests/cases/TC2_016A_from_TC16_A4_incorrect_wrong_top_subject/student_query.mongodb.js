// Student query for this case.
// Case type: tie-break flaw
// Explanation: The student finds a subject with the maximum count but uses the wrong tie-breaker.

db.subjects.aggregate([
  { $project: { _id: 0, courseCode: 1, title: 1, faculty: 1, assessmentComponentCount: { $size: "$assessment.components" } } },
  { $sort: { assessmentComponentCount: -1, title: 1 } },
  { $limit: 1 }
]);
