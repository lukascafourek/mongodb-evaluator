// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$facet": {
      "A": [
        {
          "$match": {
            "_id": "stu-2024-010"
          }
        },
        {
          "$unwind": "$enrollments"
        },
        {
          "$match": {
            "enrollments.courseCode": "CTU-CYB-240"
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": "$_id",
            "score": "$enrollments.points"
          }
        },
        {
          "$match": {
            "score": {
              "$gte": 50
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
            "_id": "stu-2024-010"
          }
        },
        {
          "$unwind": "$enrollments"
        },
        {
          "$match": {
            "enrollments.courseCode": "CTU-IOT-270"
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": "$_id",
            "score": "$enrollments.points"
          }
        },
        {
          "$match": {
            "score": {
              "$gte": 50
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
