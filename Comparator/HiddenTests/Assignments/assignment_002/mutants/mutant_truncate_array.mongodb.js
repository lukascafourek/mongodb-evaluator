db.subjects.aggregate([
  { $match: { "schedule.labs.0": { $exists: true } } },
  { $project: { _id: 0, courseCode: 1, title: 1, credits: 1, labs: { $slice: ["$schedule.labs", 1] } } },
  { $sort: { courseCode: 1 } }
])
