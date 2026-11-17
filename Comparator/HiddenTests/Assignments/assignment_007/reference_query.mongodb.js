db.students.aggregate([
  { $match: { "address.city": "Prague" } },
  {
    $project: {
      _id: 0,
      address: {
        street: "$address.street",
        house: "$address.house"
      }
    }
  }
])
