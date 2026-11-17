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
      "celkemKreditu": {
        "$add": [
          "$completedCredits",
          "$extraCredits"
        ]
      },
      "phone": 1,
      "city": "$address.city",
      "zip": "$address.zip",
      "prumer": {
        "$avg": "$scores"
      }
    }
  },
  {
    "$sort": {
      "prumer": -1,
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
