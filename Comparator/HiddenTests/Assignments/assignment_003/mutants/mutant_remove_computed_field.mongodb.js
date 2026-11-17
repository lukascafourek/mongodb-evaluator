db.subjects.aggregate([
  { $match: { credits: { $gte: 5 } } },
  { $group: { _id: "$faculty", subjectCount: { $sum: 1 }, totalCredits: { $sum: "$credits" } } },
  { $project: { _id: 0, faculty: "$_id", subjectCount: 1 } },
  { $sort: { subjectCount: -1, faculty: 1 } }
])
