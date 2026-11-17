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
