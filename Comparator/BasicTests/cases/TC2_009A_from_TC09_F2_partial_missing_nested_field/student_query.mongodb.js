// Student query for this case.
// Case type: nested projection flaw
// Explanation: The student omits the nested exam flag from the returned evaluation information.

db.subjects.findOne(
  { courseCode: "CTU-MDB-201" },
  {
    _id: 0,
    courseCode: 1,
    title: 1,
    credits: 1,
    language: 1,
    instructors: 1,
    "assessment.components": 1
  }
);
