// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": "stu-2024-037"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "name": {
        "$concat": [
          {
            "$substrCP": [
              "$firstName",
              0,
              2
            ]
          },
          "é",
          {
            "$substrCP": [
              "$firstName",
              3,
              2
            ]
          }
        ]
      }
    }
  }
]);
