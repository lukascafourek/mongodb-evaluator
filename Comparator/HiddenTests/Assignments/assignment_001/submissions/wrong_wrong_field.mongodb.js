db.students.aggregate([{ $match: { points: { $gte: 90 } } }, { $project: { _id: 0, name: 1, email: 1, score: 1 } }, { $sort: { score: -1 } }])
