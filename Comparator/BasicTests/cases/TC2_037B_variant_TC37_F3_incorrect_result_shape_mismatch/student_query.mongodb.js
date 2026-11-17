// Student query for this case.
// Case type: result shape flaw
// Explanation: The student returns an example matching subject instead of a numeric count.

db.subjects.find(
  {
    semesterOffered: "summer",
    "assessment.components.type": /project|assignment|lab|report|presentation|brief|challenge/i
  },
  { _id: 0, courseCode: 1, title: 1 }
).limit(1);

// Tests2 variant B: changed policy to forbid actually used command `find`
