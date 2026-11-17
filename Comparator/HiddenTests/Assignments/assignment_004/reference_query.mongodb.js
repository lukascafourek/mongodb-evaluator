db.students.aggregate([{ $match: { score: { $gte: 90 } } }, { $project: { _id: 0, name: 1, email: 1, score: 1 } }, { $sort: { score: -1 } }])
