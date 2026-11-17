// Reference query that solves the task.
db.subjects.find(
  { language: "English", semesterOffered: "summer" },
  { _id: 0, courseCode: 1, title: 1 }
).sort({ courseCode: 1 });
