db.students.aggregate([
  { $match: { "address.city": "Brno" } },
  { $project: { _id: 0, street: "$address.street", house: "$address.house" } }
])
