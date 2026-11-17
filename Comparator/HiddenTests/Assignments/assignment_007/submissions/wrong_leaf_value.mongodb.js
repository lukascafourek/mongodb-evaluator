db.students.aggregate([
  { $match: { "address.city": "Prague" } },
  { $project: { _id: 0, street: "$address.city", house: "$address.house" } }
])
