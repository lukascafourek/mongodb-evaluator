// Student query for this case.
// Case type: correct alternative
// Explanation: The student uses different names for computed fields, but values match.

db.subjects.aggregate([
  { $match: { semesterOffered: "summer" } },
  { $group: { _id: "$faculty", count: { $sum: 1 }, avgCredits: { $avg: "$credits" } } },
  { $project: { _id: 0, faculty: "$_id", count: 1, avgCredits: { $round: ["$avgCredits", 2] } } },
  { $sort: { count: -1, faculty: 1 } }
]);

// Tests2 variant B: added required policy command `aggregate` that the student query satisfies
