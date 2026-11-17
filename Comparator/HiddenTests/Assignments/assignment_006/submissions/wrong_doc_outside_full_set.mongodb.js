db.students.find(
  { electives: { $in: ["Database Systems", "Database Administration"] } },
  { _id: 0, name: 1, email: 1, score: 1 }
).sort({ score: -1 }).limit(5)
