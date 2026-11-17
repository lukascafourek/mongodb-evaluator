// Student query for this case.
// Case type: array projection flaw
// Explanation: The student duplicates one nested assessment component while projecting the document.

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
        components: {
          $concatArrays: [
            "$assessment.components",
            [ { $arrayElemAt: ["$assessment.components", 0] } ]
          ]
        }
      }
    }
  }
]);
