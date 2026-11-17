// Reference query that solves the task.
db.students.aggregate([
  { $unwind: "$enrollments" },
  { $match: { "enrollments.status": "passed" } },
  {
    $group: {
      _id: "$enrollments.courseCode",
      passedCount: { $sum: 1 }
    }
  },
  {
    $lookup: {
      from: "subjects",
      localField: "_id",
      foreignField: "courseCode",
      as: "subject"
    }
  },
  { $unwind: "$subject" },
  {
    $project: {
      _id: 0,
      courseCode: "$_id",
      title: "$subject.title",
      passedCount: 1
    }
  },
  { $sort: { passedCount: -1, courseCode: 1 } }
]);
