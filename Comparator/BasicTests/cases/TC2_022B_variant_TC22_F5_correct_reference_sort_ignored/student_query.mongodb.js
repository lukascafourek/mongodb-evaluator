// Student query for this case.
// Case type: correct alternative
// Explanation: Same filter/projection as reference, but reverse order; the task does not require order.

db.subjects.find(
  {
    $expr: {
      $or: [
        { $eq: [{ $type: "$instructors" }, "object"] },
        { $eq: [{ $type: "$semesterOffered" }, "string"] },
        { $eq: [{ $type: "$prerequisites" }, "string"] },
        { $eq: [{ $type: "$tags" }, "string"] }
      ]
    }
  },
  {
    _id: 0,
    courseCode: 1,
    title: 1,
    instructors: 1,
    semesterOffered: 1,
    prerequisites: 1,
    tags: 1
  }
).sort({ courseCode: -1 });

// Tests2 variant B: added required policy command `find` that the student query satisfies
