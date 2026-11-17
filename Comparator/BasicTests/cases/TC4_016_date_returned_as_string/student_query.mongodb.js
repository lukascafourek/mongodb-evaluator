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
      "instant": {
        "$concat": [
          "$dateOfBirth",
          "T00:00:00.000Z"
        ]
      }
    }
  }
]);
