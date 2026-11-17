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
          3
        ]
      },
      "averageScore": {
        "$function": {
          "body": "function(scores){return scores.reduce((a,b)=>a+b,0)/scores.length}",
          "args": [
            "$scores"
          ],
          "lang": "js"
        }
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
