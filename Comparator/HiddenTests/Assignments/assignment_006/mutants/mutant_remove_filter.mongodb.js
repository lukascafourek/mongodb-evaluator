db.students.find({}, { _id: 0, name: 1, email: 1, score: 1 }).limit(5)
