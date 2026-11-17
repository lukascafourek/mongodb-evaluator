// Reference query that solves the task.
db.students.find({
  "address.city": "Prague",
  $or: [
    { interests: /database|databases|NoSQL|MongoDB|distributed/i },
    { primaryCourseCode: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
    { completedCourseCodes: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
    { "enrollments.courseCode": { $in: ["CTU-DBS-101", "CTU-MDB-201"] } }
  ]
}).sort({ firstName: 1, studentNumber: 1 });
