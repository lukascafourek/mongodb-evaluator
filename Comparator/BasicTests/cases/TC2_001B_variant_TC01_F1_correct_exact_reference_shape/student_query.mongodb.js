// Student query for this case.
// Case type: correct alternative
// Explanation: Equivalent find solution with the same command required by policy.

db.students.find(
  {
    $and: [
      { "address.city": "Prague" },
      {
        $or: [
          { interests: /database|databases|NoSQL|MongoDB|distributed/i },
          { primaryCourseCode: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
          { completedCourseCodes: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
          { "enrollments.courseCode": { $in: ["CTU-DBS-101", "CTU-MDB-201"] } }
        ]
      }
    ]
  },
  {
    _id: 0,
    studentNumber: 1,
    firstName: 1,
    surname: 1,
    "last name": 1,
    "address.city": 1,
    interests: 1,
    primaryCourseCode: 1,
    completedCourseCodes: 1,
    enrollments: 1
  }
).sort({ firstName: 1, studentNumber: 1 });

// Tests2 variant B: added required policy command `find` that the student query satisfies
