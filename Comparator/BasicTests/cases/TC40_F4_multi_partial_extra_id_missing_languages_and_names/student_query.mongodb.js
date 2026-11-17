// Student query for this case.
db.students.find(
  {
    languages: "English",
    enrollments: {
      $elemMatch: {
        status: "passed",
        points: { $gte: 90 }
      }
    }
  },
  {
    studentNumber: 1,
    firstName: 1,
    enrollments: 1
  }
).sort({ firstName: 1, studentNumber: 1 });
