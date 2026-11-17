// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": "stu-2024-003"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "items": {
        "$concatArrays": [
          [
            {
              "$arrayElemAt": [
                "$languages",
                0
              ]
            }
          ],
          "$languages"
        ]
      }
    }
  }
]);
