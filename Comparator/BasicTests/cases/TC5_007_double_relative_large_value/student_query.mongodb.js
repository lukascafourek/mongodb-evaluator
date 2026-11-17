// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": "subj-002"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "value": {
        "$add": [
          {
            "$toDouble": {
              "$multiply": [
                "$credits",
                200000000000
              ]
            }
          },
          0.5
        ]
      }
    }
  }
], { promoteValues: false });
