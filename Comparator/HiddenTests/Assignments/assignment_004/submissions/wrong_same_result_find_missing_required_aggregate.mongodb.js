({
  toArray: async () => (await db.students.find({ score: { $gte: 90 } }, { _id: 0, name: 1, email: 1, score: 1 }))
    .toArray()
    .then((rows) => rows.sort((left, right) => right.score - left.score))
})
