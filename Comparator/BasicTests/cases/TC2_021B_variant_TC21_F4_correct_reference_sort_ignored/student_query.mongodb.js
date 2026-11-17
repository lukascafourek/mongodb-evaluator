// Student query for this case.
// Case type: correct alternative
// Explanation: Same filter/projection as reference, but reverse order; the task does not require order.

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
).sort({ firstName: -1, studentNumber: -1 });

// Tests2 variant B: added required policy command `find` that the student query satisfies
