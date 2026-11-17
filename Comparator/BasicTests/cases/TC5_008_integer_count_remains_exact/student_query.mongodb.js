// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "stu-2024-001",
          "stu-2024-002",
          "stu-2024-003",
          "stu-2024-004",
          "stu-2024-005"
        ]
      }
    }
  },
  {
    "$count": "count"
  },
  {
    "$set": {
      "count": {
        "$add": [
          "$count",
          1
        ]
      }
    }
  }
]);
