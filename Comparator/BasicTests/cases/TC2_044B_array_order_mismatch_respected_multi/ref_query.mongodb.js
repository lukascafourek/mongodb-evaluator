// Reference query that solves the task.
db.subjects.findOne(
  { courseCode: "CTU-MDB-201" },
  {
    _id: 0,
    courseCode: 1,
    title: 1,
    credits: 1,
    language: 1,
    instructors: 1,
    assessment: 1
  }
);
