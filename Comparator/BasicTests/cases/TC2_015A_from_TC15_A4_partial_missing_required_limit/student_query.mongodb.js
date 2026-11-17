// Student query for this case.
// Case type: limit flaw
// Explanation: The student computes the correct ordering but forgets the required top-1 limit.

db.subjects.aggregate([
  { $project: { _id: 0, courseCode: 1, title: 1, faculty: 1, assessmentComponentCount: { $size: "$assessment.components" } } },
  { $sort: { assessmentComponentCount: -1, courseCode: 1 } }
]);
