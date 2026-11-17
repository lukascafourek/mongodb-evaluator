// Student query for this case.
// Case type: correct alternative
// Explanation: The student returns full documents and a different order; the task does not constrain projection or order.

db.subjects.find({ language: "English", semesterOffered: "summer" }).sort({ courseCode: -1 });
