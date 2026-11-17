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
    "$sort": {
      "_id": 1
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "name": "$firstName"
    }
  }
]);
