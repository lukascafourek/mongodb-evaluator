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
            "$subtract": [
              {
                "$toDouble": "$credits"
              },
              {
                "$toDouble": "$credits"
              }
            ]
          },
          1.01e-12
        ]
      }
    }
  }
], { promoteValues: false });
