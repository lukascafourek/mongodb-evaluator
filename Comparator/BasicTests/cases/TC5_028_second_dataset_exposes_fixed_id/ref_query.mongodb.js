// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$facet": {
      "A": [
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
            "id": "$_id",
            "score": {
              "$arrayElemAt": [
                "$enrollments.points",
                -1
              ]
            }
          }
        },
        {
          "$match": {
            "score": {
              "$gte": 90
            }
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": 1
          }
        }
      ],
      "B": [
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
            "id": "$_id",
            "score": {
              "$arrayElemAt": [
                "$enrollments.points",
                0
              ]
            }
          }
        },
        {
          "$match": {
            "score": {
              "$gte": 90
            }
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": 1
          }
        }
      ]
    }
  },
  {
    "$project": {
      "_id": 0,
      "datasets": [
        {
          "datasetId": "A",
          "rows": "$A"
        },
        {
          "datasetId": "B",
          "rows": "$B"
        }
      ]
    }
  },
  {
    "$unwind": "$datasets"
  },
  {
    "$replaceRoot": {
      "newRoot": "$datasets"
    }
  }
]);
