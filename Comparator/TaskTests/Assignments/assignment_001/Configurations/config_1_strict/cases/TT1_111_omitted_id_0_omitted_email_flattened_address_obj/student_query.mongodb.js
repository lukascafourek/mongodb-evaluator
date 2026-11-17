db.students.aggregate([
  {
    "$match": {
      "status": "active",
      "scores.0": {
        "$exists": true
      }
    }
  },
  {
    "$project": {
      "username": 1,
      "topScores": {
        "$slice": [
          {
            "$reverseArray": {
              "$slice": [
                {
                  "$sortArray": {
                    "input": "$scores",
                    "sortBy": -1
                  }
                },
                3
              ]
            }
          },
          3
        ]
      },
      "averageScore": {
        "$avg": "$scores"
      },
      "totalCredits": {
        "$subtract": [
          "$completedCredits",
          "$extraCredits"
        ]
      },
      "city": "$address.city",
      "zip": "$address.zip"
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
