// Student query for this case.
// Case type: correct alternative
// Explanation: The student returns a smaller visible shape for the same matching students.

db.students.find({
  "address.city": "Prague",
  $or: [
    { interests: /database|databases|NoSQL|MongoDB|distributed/i },
    { primaryCourseCode: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
    { completedCourseCodes: { $in: ["CTU-DBS-101", "CTU-MDB-201"] } },
    { "enrollments.courseCode": { $in: ["CTU-DBS-101", "CTU-MDB-201"] } }
  ]
}, { _id: 0, studentNumber: 1, firstName: 1 }).sort({ firstName: 1, studentNumber: 1 });

// Tests2 variant B: added required policy command `find` that the student query satisfies
