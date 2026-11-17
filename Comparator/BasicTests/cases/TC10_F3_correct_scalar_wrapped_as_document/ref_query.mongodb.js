// Reference query that solves the task.
db.subjects.countDocuments({
  semesterOffered: "summer",
  "assessment.components.type": {
    $regex: /project|assignment|lab|report|presentation|brief|challenge/i
  }
});
