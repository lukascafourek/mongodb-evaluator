// Reference query that solves the task.
db.subjects.aggregate([
  { $match: { "schedule.labs.0": { $exists: true } } },
  {
    $group: {
      _id: "$schedule.campus",
      courseCount: { $sum: 1 },
      averageCredits: { $avg: "$credits" },
      courses: {
        $push: {
          courseCode: "$courseCode",
          title: "$title",
          credits: "$credits"
        }
      }
    }
  },
  {
    $project: {
      _id: 0,
      campus: "$_id",
      courseCount: 1,
      averageCredits: { $round: ["$averageCredits", 2] },
      courses: 1
    }
  },
  { $sort: { courseCount: -1, campus: 1 } }
]);
