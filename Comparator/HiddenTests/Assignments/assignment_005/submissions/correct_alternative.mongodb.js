db.subjects.aggregate([
  {
    $match: {
      $expr: {
        $gt: [
          { $size: { $cond: [{ $isArray: "$schedule.labs" }, "$schedule.labs", []] } },
          0
        ]
      }
    }
  },
  { $project: { _id: 0, courseCode: 1, title: 1, credits: 1, labs: "$schedule.labs" } },
  { $sort: { courseCode: 1 } }
])
