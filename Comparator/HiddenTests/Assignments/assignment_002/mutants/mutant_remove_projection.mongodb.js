db.subjects.aggregate([
  { $match: { "schedule.labs.0": { $exists: true } } },
  { $sort: { courseCode: 1 } }
])
