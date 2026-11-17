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
        "$subtract": [
          {
            "$toDouble": "$credits"
          },
          {
            "$toDouble": "$credits"
          }
        ]
      }
    }
  }
], { promoteValues: false });
