// Reference query that solves the task.
db.subjects.aggregate([
  { $match: { semesterOffered: "summer" } },
  {
    $group: {
      _id: "$faculty",
      subjectCount: { $sum: 1 },
      averageCredits: { $avg: "$credits" }
    }
  },
  {
    $project: {
      _id: 0,
      faculty: "$_id",
      subjectCount: 1,
      averageCredits: { $round: ["$averageCredits", 2] }
    }
  },
  { $sort: { subjectCount: -1, faculty: 1 } }
]);
