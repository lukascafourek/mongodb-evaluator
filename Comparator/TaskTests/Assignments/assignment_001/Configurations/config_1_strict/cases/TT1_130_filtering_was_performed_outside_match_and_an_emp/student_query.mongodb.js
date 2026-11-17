db.students.aggregate([
  {
    "$match": {}
  },
  {
    "$redact": {
      "$cond": [
        {
          "$and": [
            {
              "$eq": [
                "$status",
                "active"
              ]
            },
            {
              "$gt": [
                {
                  "$size": {
                    "$ifNull": [
                      "$scores",
                      []
                    ]
                  }
                },
                0
              ]
            }
          ]
        },
        "$$KEEP",
        "$$PRUNE"
      ]
    }
  },
  {
    "$project": {
      "_id": 0,
      "username": 1,
      "email": 1,
      "address": {
        "city": "$address.city",
        "zip": "$address.zip"
      },
      "topScores": {
        "$slice": [
          {
            "$sortArray": {
              "input": "$scores",
              "sortBy": -1
            }
          },
          3
        ]
      },
      "averageScore": {
        "$avg": "$scores"
      },
      "totalCredits": {
        "$add": [
          "$completedCredits",
          "$extraCredits"
        ]
      }
    }
  },
  {
    "$sort": {
      "averageScore": -1,
      "username": 1
    }
  },
  {
    "$skip": 1
  },
  {
    "$limit": 5
  }
]);
