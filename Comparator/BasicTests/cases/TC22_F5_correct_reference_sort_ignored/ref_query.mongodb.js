// Reference query that solves the task.
db.subjects.find(
  {
    $expr: {
      $or: [
        { $eq: [{ $type: "$instructors" }, "object"] },
        { $eq: [{ $type: "$semesterOffered" }, "string"] },
        { $eq: [{ $type: "$prerequisites" }, "string"] },
        { $eq: [{ $type: "$tags" }, "string"] }
      ]
    }
  },
  {
    _id: 0,
    courseCode: 1,
    title: 1,
    instructors: 1,
    semesterOffered: 1,
    prerequisites: 1,
    tags: 1
  }
).sort({ courseCode: 1 });
