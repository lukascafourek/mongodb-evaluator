// Student query for this case.
// Case type: grouping flaw
// Explanation: The student groups by department instead of academic unit, producing different group rows.

db.subjects.aggregate([
  { $match: { semesterOffered: "summer" } },
  { $group: { _id: "$department", subjectCount: { $sum: 1 }, averageCredits: { $avg: "$credits" } } },
  { $project: { _id: 0, faculty: "$_id", subjectCount: 1, averageCredits: { $round: ["$averageCredits", 2] } } },
  { $sort: { subjectCount: -1, faculty: 1 } }
]);

// Tests2 variant B: changed policy to forbid actually used command `aggregate`
