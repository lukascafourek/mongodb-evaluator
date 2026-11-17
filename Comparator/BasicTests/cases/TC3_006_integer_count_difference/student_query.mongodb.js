// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "courseCode": "CTU-DBS-101"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$courseCode",
      "count": {
        "$add": [
          {
            "$size": "$assessment.components"
          },
          1
        ]
      }
    }
  }
]);
