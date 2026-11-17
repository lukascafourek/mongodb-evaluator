db.students.aggregate([
  { $match: { address: { $ne: null } } },
  { $project: { _id: 0, street: "$address.street", house: "$address.house" } }
])
