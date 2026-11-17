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
    "$project": {
      "_id": 0,
      "username": 1,
      "department": 1,
      "reviewScores": {
        "$sortArray": {
          "input": "$thesis.reviewScores",
          "sortBy": -1
        }
      },
      "totalPoints": {
        "$add": [
          "$thesis.basePoints",
          "$bonusPoints"
        ]
      },
      "title": "$thesis.title",
      "supervisor": "$thesis.supervisor",
      "avgReviewScore": {
        "$avg": "$thesis.reviewScores"
      }
    }
  },
  {
    "$sort": {
      "avgReviewScore": -1,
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
