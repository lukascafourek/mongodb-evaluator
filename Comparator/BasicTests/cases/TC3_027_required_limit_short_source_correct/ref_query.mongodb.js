// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "stu-2024-002",
          "stu-2024-003"
        ]
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "score": {
        "$max": "$enrollments.points"
      }
    }
  },
  {
    "$sort": {
      "score": -1,
      "id": 1
    }
  },
  {
    "$limit": 5
  }
]);
