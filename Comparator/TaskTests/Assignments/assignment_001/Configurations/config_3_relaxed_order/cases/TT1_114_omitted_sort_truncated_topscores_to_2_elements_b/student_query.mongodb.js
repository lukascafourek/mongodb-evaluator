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
            "$sortArray": {
              "input": "$scores",
              "sortBy": -1
            }
          },
          2
        ]
      },
      "averageScore": {
        "$sum": "$scores"
      }
    }
  },
  {
    "$skip": 1
  },
  {
    "$limit": 5
  }
]);
