// Reference query that solves the task.
db.students.find(
  {
    languages: "English",
    $or: [
      {
        enrollments: {
          $elemMatch: {
            status: "passed",
            points: { $gte: 90 }
          }
        }
      },
      {
        $expr: {
          $cond: [
            { $eq: [{ $type: "$enrollments" }, "object"] },
            {
              $and: [
                { $eq: ["$enrollments.status", "passed"] },
                { $gte: ["$enrollments.points", 90] }
              ]
            },
            false
          ]
        }
      }
    ]
  },
  {
    _id: 0,
    studentNumber: 1,
    firstName: 1,
    surname: 1,
    "last name": 1,
    languages: 1,
    enrollments: 1
  }
).sort({ firstName: 1, studentNumber: 1 });
