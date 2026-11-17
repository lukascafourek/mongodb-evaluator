// Student query for this case.
// Case type: computed value flaw
// Explanation: The student computes the count but omits the average credit load.

db.subjects.aggregate([
  { $match: { semesterOffered: "summer" } },
  { $group: { _id: "$faculty", subjectCount: { $sum: 1 } } },
  { $project: { _id: 0, faculty: "$_id", subjectCount: 1 } },
  { $sort: { subjectCount: -1, faculty: 1 } },
  { $limit: 1 }
]);

// Tests2 variant B: limited the grouped result to one top-level document; this also retains the missing computed average
