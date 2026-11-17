db.subjects.aggregate([
  { $match: { "schedule.labs.0": { $exists: true } } },
  { $project: { _id: 0, courseCode: 1, title: 1, credits: 1, labs: { $reverseArray: "$schedule.labs" } } },
  { $sort: { courseCode: 1 } }
])
