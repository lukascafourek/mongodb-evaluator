db.subjects.aggregate([
  { $match: { $expr: { $gte: ["$credits", 5] } } },
  { $group: { _id: "$faculty", count: { $sum: 1 }, creditsTotal: { $sum: "$credits" } } },
  { $project: { _id: 0, faculty: "$_id", count: 1, creditsTotal: 1 } },
  { $sort: { creditsTotal: -1, faculty: 1 } }
])
