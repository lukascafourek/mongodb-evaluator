// Student query for this case.
// Case type: correct alternative
// Explanation: The student uses aggregation and reverses the nested assessment components array. Array order is ignored.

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
      }
    }
  },
  { $limit: 1 }
]);

// Tests2 variant B: added required policy command `aggregate` that the student query satisfies
