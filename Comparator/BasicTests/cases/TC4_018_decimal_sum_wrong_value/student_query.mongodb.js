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
      "amount": {
        "$add": [
          {
            "$toDecimal": "$credits"
          },
          {
            "$toDecimal": {
              "$concat": [
                "0.0",
                {
                  "$toString": {
                    "$add": [
                      "$credits",
                      1
                    ]
                  }
                }
              ]
            }
          }
        ]
      }
    }
  }
]);
