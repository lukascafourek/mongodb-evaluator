// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "courseCode": "CTU-WEB-150"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$courseCode",
      "average": {
        "$add": [
          {
            "$avg": "$assessment.components.weight"
          },
          0.0625
        ]
      }
    }
  }
]);
