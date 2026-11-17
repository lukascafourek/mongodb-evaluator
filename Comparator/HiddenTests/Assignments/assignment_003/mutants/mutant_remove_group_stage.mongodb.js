db.subjects.aggregate([
  { $match: { credits: { $gte: 5 } } },
  { $project: { _id: 0, faculty: 1, subjectCount: 1, totalCredits: "$credits" } },
  { $sort: { totalCredits: -1, faculty: 1 } }
])
