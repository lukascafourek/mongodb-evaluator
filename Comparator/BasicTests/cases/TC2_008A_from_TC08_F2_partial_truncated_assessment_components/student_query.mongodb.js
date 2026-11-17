// Student query for this case.
// Case type: array projection flaw
// Explanation: The student returns only the first two assessment components.

db.subjects.aggregate([
  { $match: { courseCode: "CTU-MDB-201" } },
  {
    $project: {
      _id: 0,
      courseCode: 1,
      title: 1,
      credits: 1,
      language: 1,
      instructors: 1,
      assessment: {
        exam: "$assessment.exam",
        components: { $slice: ["$assessment.components", 2] }
      }
    }
  },
  { $limit: 1 }
]);
