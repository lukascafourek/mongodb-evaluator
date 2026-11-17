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
        "$sortArray": {
          "input": {
            "$setUnion": [
              "$enrollments.status",
              []
            ]
          },
          "sortBy": 1
        }
      }
    }
  }
]);
