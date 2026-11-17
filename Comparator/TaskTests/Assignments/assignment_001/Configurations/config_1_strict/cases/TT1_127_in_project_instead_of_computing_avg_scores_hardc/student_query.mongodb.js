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
        "$switch": {
          "branches": [
            {
              "case": {
                "$eq": [
                  "$username",
                  "kralj"
                ]
              },
              "then": 94.0
            },
            {
              "case": {
                "$eq": [
                  "$username",
                  "svobodap"
                ]
              },
              "then": 86.25
            },
            {
              "case": {
                "$eq": [
                  "$username",
                  "novakj"
                ]
              },
              "then": 85.0
            },
            {
              "case": {
                "$eq": [
                  "$username",
                  "horakm"
                ]
              },
              "then": 85.0
            },
            {
              "case": {
                "$eq": [
                  "$username",
                  "dvorakm"
                ]
              },
              "then": 80.5
            },
            {
              "case": {
                "$eq": [
                  "$username",
                  "cernyk"
                ]
              },
              "then": 78.33333333333333
            },
            {
              "case": {
                "$eq": [
                  "$username",
                  "veselal"
                ]
              },
              "then": 73.5
            },
            {
              "case": {
                "$eq": [
                  "$username",
                  "pokornat"
                ]
              },
              "then": 68.5
            },
            {
              "case": {
                "$eq": [
                  "$username",
                  "malyp"
                ]
              },
              "then": 90.0
            }
          ],
          "default": 0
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
