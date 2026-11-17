// Reference query that solves the task using the current aggregation pipeline.
// This is the accepted modern implementation for this policy test.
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
  { $sort: { studentNumber: 1 } }
]);
