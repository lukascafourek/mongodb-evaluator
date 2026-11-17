// Reference query that solves the task.
db.students.aggregate([
  { $unwind: "$enrollments" },
  { $match: { "enrollments.status": "enrolled" } },
  {
    $lookup: {
      from: "subjects",
      localField: "enrollments.courseCode",
      foreignField: "courseCode",
      as: "subject"
    }
  },
  { $unwind: "$subject" },
  { $match: { "subject.semesterOffered": "summer" } },
  { $group: { _id: "$studentNumber" } },
  { $count: "activeSummerStudentCount" }
]);
