// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": "stu-2024-001"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "name": {
        "$concat": [
          {
            "$toUpper": "$firstName"
          },
          "SS"
        ]
      }
    }
  }
]);
