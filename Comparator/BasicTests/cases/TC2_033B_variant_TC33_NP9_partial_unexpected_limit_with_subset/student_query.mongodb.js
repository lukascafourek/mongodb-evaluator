// Student query for this case.
// Case type: limit flaw
// Explanation: The student applies an unexpected limit, returning only a valid subset.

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
  { _id: 0, studentNumber: 1 }
).sort({ studentNumber: 1 }).limit(1);

// Tests2 variant B: reduced the unexpected top-level limit from three documents to one
