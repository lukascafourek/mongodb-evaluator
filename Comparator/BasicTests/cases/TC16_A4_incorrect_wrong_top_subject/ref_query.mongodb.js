// Reference query that solves the task.
db.subjects.aggregate([
  {
    $project: {
      _id: 0,
      courseCode: 1,
      title: 1,
      faculty: 1,
      assessmentComponentCount: { $size: "$assessment.components" }
    }
  },
  { $sort: { assessmentComponentCount: -1, courseCode: 1 } },
  { $limit: 1 }
]);
