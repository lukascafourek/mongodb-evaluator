// Student query for this case.
// Case type: correct alternative
// Explanation: The task requires most frequent subjects first, but does not specify the tie-breaker.

db.students.aggregate([
  { $unwind: "$enrollments" },
  { $match: { "enrollments.status": "passed" } },
  {
    $group: {
      _id: "$enrollments.courseCode",
      passedCount: { $sum: 1 }
    }
  },
  {
    $lookup: {
      from: "subjects",
      localField: "_id",
      foreignField: "courseCode",
      as: "subject"
    }
  },
  { $unwind: "$subject" },
  {
    $project: {
      _id: 0,
      courseCode: "$_id",
      title: "$subject.title",
      passedCount: 1
    }
  },
  { $sort: { passedCount: -1, title: -1 } }
]);

// Tests2 variant B: added required policy command `aggregate` that the student query satisfies
