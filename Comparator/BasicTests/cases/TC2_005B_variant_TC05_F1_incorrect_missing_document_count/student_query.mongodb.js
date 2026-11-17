// Student query for this case.
// Case type: filter flaw
// Explanation: The student only checks interest terms and also misses the singular word `database`, so required students connected through courses or singular wording are omitted.

db.students.find(
  {
    "address.city": "Prague",
    interests: /databases|NoSQL|MongoDB|distributed/i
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

// Tests2 variant B: changed policy to forbid actually used command `find`
