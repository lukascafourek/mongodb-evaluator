// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "stu-2024-001",
          "stu-2024-002",
          "stu-2024-003"
        ]
      }
    }
  },
  {
    "$match": {
      "_id": {
        "$in": [
          "stu-2024-001",
          "stu-2024-002"
        ]
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id"
    }
  },
  {
    "$sort": {
      "id": 1
    }
  },
  {
    "$limit": 1
  }
]);
