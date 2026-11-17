// Student query for this case.
// Case type: projection flaw
// Explanation: The student forgets `_id: 0`, so MongoDB returns the system identifier.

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
).sort({ firstName: 1, studentNumber: 1 }).toArray()
  .map((row) => ({ ...row, tests2ExtraField: "extra-for-tests2" }));

// Tests2 variant B: added `tests2ExtraField` to matched student objects to force an additional EXTRA_FIELD issue
