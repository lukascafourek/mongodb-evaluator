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
      "totalCredits": {
        "$add": [
          "$completedCredits",
          "$extraCredits"
        ]
      },
      "phone": 1,
      "city": "$address.city",
      "zip": "$address.zip",
      "bodovyPrumer": {
        "$avg": "$scores"
      }
    }
  },
  {
    "$sort": {
      "bodovyPrumer": -1,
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
