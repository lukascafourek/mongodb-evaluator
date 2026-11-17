// Reference query that solves the task.
db.students.find(
  { "address.city": "Brno" },
  { _id: 0, studentNumber: 1, firstName: 1 }
).sort({ studentNumber: 1 });
