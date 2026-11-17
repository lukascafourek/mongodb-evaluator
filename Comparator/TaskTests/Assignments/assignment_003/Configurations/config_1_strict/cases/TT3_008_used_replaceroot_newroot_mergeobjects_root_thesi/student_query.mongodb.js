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
    "$unwind": "$thesis"
  },
  {
    "$match": {
      "thesis.status": "approved"
    }
  },
  {
    "$replaceRoot": {
      "newRoot": {
        "$mergeObjects": [
          "$$ROOT",
          "$thesis"
        ]
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "username": 1,
      "department": 1,
      "thesis": {
        "title": "$thesis.title",
        "supervisor": "$thesis.supervisor"
      },
      "reviewScores": {
        "$sortArray": {
          "input": "$thesis.reviewScores",
          "sortBy": -1
        }
      },
      "averageReviewScore": {
        "$avg": "$thesis.reviewScores"
      },
      "totalPoints": {
        "$add": [
          "$thesis.basePoints",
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
