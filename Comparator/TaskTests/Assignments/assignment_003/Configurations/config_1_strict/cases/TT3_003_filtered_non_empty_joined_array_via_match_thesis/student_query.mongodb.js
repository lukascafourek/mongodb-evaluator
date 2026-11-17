db.students.aggregate([
  {
    "$match": {
      "status": "active"
    }
  },
  {
    "$lookup": {
      "from": "theses",
      "localField": "thesisId",
      "foreignField": "_id",
      "as": "thesis"
    }
  },
  {
    "$match": {
      "thesis.status": "approved"
    }
  },
  {
    "$project": {
      "_id": 0,
      "username": 1,
      "department": 1,
      "thesis": {
        "$let": {
          "vars": {
            "joined": {
              "$first": "$thesis"
            }
          },
          "in": {
            "title": "$$joined.title",
            "supervisor": "$$joined.supervisor"
          }
        }
      },
      "reviewScores": {
        "$sortArray": {
          "input": {
            "$first": "$thesis.reviewScores"
          },
          "sortBy": -1
        }
      },
      "averageReviewScore": {
        "$avg": {
          "$first": "$thesis.reviewScores"
        }
      },
      "totalPoints": {
        "$add": [
          {
            "$first": "$thesis.basePoints"
          },
          "$bonusPoints"
        ]
      }
    }
  },
  {
    "$sort": {
      "averageReviewScore": -1,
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
