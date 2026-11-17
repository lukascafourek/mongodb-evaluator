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
      "items": [
        {
          "$arrayElemAt": [
            "$enrollments.status",
            0
          ]
        },
        {
          "$arrayElemAt": [
            "$enrollments.status",
            2
          ]
        },
        {
          "$arrayElemAt": [
            "$enrollments.status",
            1
          ]
        }
      ]
    }
  }
]);
