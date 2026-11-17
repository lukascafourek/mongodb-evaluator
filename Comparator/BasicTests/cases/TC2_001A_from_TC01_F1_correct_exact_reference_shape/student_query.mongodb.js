// Student query for this case.
// Case type: correct alternative
// Explanation: Equivalent aggregation solution that returns the same visible rows.

db.students.aggregate([
  {
    $match: {
      "address.city": "Prague",
      $or: [
        { interests: /database|databases|NoSQL|MongoDB|distributed/i },
        { primaryCourseCode: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
        { completedCourseCodes: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
        { "enrollments.courseCode": { $in: ["CTU-DBS-101", "CTU-MDB-201"] } }
      ]
    }
  },
  {
    $project: {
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
  },
  { $sort: { firstName: 1, studentNumber: 1 } }
]);
