// Student query for this case.
db.students.aggregate([
  { $unwind: "$enrollments" },
  { $match: { "enrollments.status": { $in: ["passed", "enrolled"] } } },
  { $group: { _id: "$enrollments.courseCode", passedCount: { $sum: 1 } } },
  { $project: { _id: 0, courseCode: "$_id", passedCount: 1 } },
  { $sort: { passedCount: -1, courseCode: 1 } }
]);

// Tests2 variant B: changed policy to forbid actually used command `aggregate`
