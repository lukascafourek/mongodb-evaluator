db.students.aggregate([
  {
    "$match": {
      "status": "active"
    }
  },
  {
    "$lookup": {
      "from": "theses",
      "let": {
        "tid": "$thesisId"
      },
      "pipeline": [
        {
          "$match": {
            "$expr": {
              "$eq": [
                "$_id",
                "$$tid"
              ]
            },
            "status": "approved"
          }
        }
      ],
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
