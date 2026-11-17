// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "subj-001",
          "subj-017",
          "subj-018"
        ]
      }
    }
  },
  {
    "$group": {
      "_id": {
        "labDay": {
          "$ifNull": [
            {
              "$arrayElemAt": [
                "$schedule.labs.day",
                0
              ]
            },
            null
          ]
        },
        "level": "$level"
      },
      "count": {
        "$sum": 1
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "labDay": "$_id.labDay",
      "level": "$_id.level",
      "count": "$count"
    }
  },
  {
    "$sort": {
      "labDay": 1,
      "level": 1
    }
  }
]);
