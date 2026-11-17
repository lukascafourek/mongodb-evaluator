// Student query for this case.
// Case type: multi-error array order/projection flaw
// Explanation: The student reverses the assessment components order and returns an extra field.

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
        components: { $reverseArray: "$assessment.components" }
      },
      tests2ExtraField: { $literal: "array-order-extra" }
    }
  },
  { $limit: 1 }
]);
