db.students.find(
  { electives: "Database Systems" },
  { _id: 0, name: 1, email: 1, score: 1 }
).limit(3)
