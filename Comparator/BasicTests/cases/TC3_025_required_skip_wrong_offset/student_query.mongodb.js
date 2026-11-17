// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "stu-2024-001",
          "stu-2024-002",
          "stu-2024-003",
          "stu-2024-004"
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
    "$skip": 2
  },
  {
    "$limit": 2
  }
]);
