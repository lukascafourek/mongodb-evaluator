// Student query for this case.
// Case type: correct alternative
// Explanation: The student returns the same location groups, but the generated courses array order differs.

db.subjects.aggregate([
  { $match: { "schedule.labs.0": { $exists: true } } },
  { $sort: { courseCode: -1 } },
  { $group: { _id: "$schedule.campus", courseCount: { $sum: 1 }, averageCredits: { $avg: "$credits" }, courses: { $push: { courseCode: "$courseCode", title: "$title", credits: "$credits" } } } },
  { $project: { _id: 0, campus: "$_id", courseCount: 1, averageCredits: { $round: ["$averageCredits", 2] }, courses: 1 } },
  { $sort: { courseCount: -1, campus: 1 } }
]);

// Tests2 variant B: added required policy command `aggregate` that the student query satisfies
