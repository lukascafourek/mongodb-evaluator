({
  toArray: async () => (await db.subjects.find({ "schedule.labs.0": { $exists: true } }))
    .toArray()
    .then((rows) => rows
      .sort((left, right) => left.courseCode.localeCompare(right.courseCode))
      .map((subject) => ({
        courseCode: subject.courseCode,
        title: subject.title,
        credits: subject.credits,
        labs: subject.schedule.labs
      })))
})
