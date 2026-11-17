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
              "$subtract": [
                "$credits",
                "$credits"
              ]
            }
          },
          5e-13
        ]
      }
    }
  }
], { promoteValues: false });
