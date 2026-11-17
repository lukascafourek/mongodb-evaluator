// Student query for this case.
// Case type: projection flaw
// Explanation: The student omits course participation records from the projection.

db.students.find(
  {
    "address.city": "Prague",
    $or: [
      { interests: /database|databases|NoSQL|MongoDB|distributed/i },
      { primaryCourseCode: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
      { completedCourseCodes: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
      { "enrollments.courseCode": { $in: ["CTU-DBS-101", "CTU-MDB-201"] } }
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
  }
).sort({ firstName: 1, studentNumber: 1 });
