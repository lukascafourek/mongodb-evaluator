// Student query for this case.
// Case type: aggregation skip flaw
// Explanation: The student rewrites the task as an aggregation but applies an unexpected $skip stage.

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
  { $project: { _id: 0, studentNumber: 1 } },
  { $sort: { studentNumber: 1 } },
  { $skip: 1 }
]);
