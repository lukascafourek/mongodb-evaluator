// Query against the shared BasicTests dataset.
function selectionStages() {
  return [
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
  }
];
}
db.students.aggregate([...selectionStages(), {"$project":{"_id":0,"id":"$_id"}}, { "$limit": 1 }]);
