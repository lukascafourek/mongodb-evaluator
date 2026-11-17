// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "stu-2024-001",
          "stu-2024-002",
          "stu-2024-004",
          "stu-2024-028"
        ]
      }
    }
  },
  {
    "$sort": {
      "address.city": -1,
      "_id": -1
    }
  },
  {
    "$project": {
      "_id": 0,
      "profile": {
        "city": "$address.city"
      }
    }
  }
]);
