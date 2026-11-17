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
        "$sum": "$scores"
      },
      "totalCredits": {
        "$add": [
          "$completedCredits",
          "$extraCredits"
        ]
      },
      "phone": 1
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
