db.subjects.aggregate([
  { $match: { credits: { $gte: 5 } } },
  { $group: { _id: "$faculty", subjectCount: { $sum: 1 }, totalCredits: { $sum: "$credits" } } },
  { $sort: { totalCredits: -1, _id: 1 } }
])
