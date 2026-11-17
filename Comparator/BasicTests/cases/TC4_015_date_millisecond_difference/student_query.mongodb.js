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
        "$add": [
          {
            "$dateFromString": {
              "dateString": "$dateOfBirth"
            }
          },
          1
        ]
      }
    }
  }
]);
