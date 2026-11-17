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
).sort({ firstName: 1, studentNumber: 1 }).toArray()
  .map((row) => ({ ...row, tests2ExtraField: "extra-for-tests2" }));

// Tests2 variant B: added `tests2ExtraField` to matched student objects to force an additional EXTRA_FIELD issue
