// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": "stu-2024-004"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "items": {
        "$filter": {
          "input": "$enrollments.status",
          "as": "item",
          "cond": {
            "$eq": [
              "$$item",
              "absent"
            ]
          }
        }
      }
    }
  }
]);
