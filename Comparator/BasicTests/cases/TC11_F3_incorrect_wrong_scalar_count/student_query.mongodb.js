// Student query for this case.
// Case type: filter flaw
// Explanation: The student omits some hands-on assessment types from the regex, so the count is too low.

db.subjects.countDocuments({
  semesterOffered: "summer",
  "assessment.components.type": {
    $regex: /project|assignment|lab|report|presentation/i
  }
});
