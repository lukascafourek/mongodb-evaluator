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
          2e-12
        ]
      }
    }
  }
], { promoteValues: false });
