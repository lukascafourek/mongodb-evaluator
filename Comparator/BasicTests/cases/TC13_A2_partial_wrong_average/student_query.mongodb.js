// Student query for this case.
// Case type: computed value flaw
// Explanation: The student truncates the average instead of rounding it.

db.subjects.aggregate([
  { $match: { semesterOffered: "summer" } },
  { $group: { _id: "$faculty", subjectCount: { $sum: 1 }, averageCredits: { $avg: "$credits" } } },
  { $project: { _id: 0, faculty: "$_id", subjectCount: 1, averageCredits: { $trunc: "$averageCredits" } } },
  { $sort: { subjectCount: -1, faculty: 1 } }
]);
