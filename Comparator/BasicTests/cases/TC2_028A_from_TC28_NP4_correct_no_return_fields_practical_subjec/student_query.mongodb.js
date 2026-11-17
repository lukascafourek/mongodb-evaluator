// Student query for this case.
// Case type: correct alternative
// Explanation: The student returns the correct practical-class subjects with a smaller shape and different order.

db.subjects.find(
  { "schedule.labs.0": { $exists: true } },
  { _id: 0, courseCode: 1, title: 1 }
).sort({ courseCode: -1 });
