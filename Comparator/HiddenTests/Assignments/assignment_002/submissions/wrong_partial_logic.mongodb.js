db.subjects.aggregate([
  { $match: { "instructors.role": "lab tutor" } },
  { $project: { _id: 0, courseCode: 1, title: 1, credits: 1, labs: "$schedule.labs" } },
  { $sort: { courseCode: 1 } }
])
