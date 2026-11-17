db.subjects.aggregate([
  { $match: { credits: { $gte: 5 } } },
  { $group: { _id: "$department", subjectCount: { $sum: 1 }, totalCredits: { $sum: "$credits" } } },
  { $project: { _id: 0, faculty: "$_id", subjectCount: 1, totalCredits: 1 } },
  { $sort: { totalCredits: -1, faculty: 1 } }
])
