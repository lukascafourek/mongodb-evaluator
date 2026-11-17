db.students.aggregate([{ $match: { score: { $gte: 90 } } }, { $sort: { score: -1 } }])
