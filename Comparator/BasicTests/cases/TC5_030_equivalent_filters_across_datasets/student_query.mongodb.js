// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$facet": {
      "A": [
        {
          "$match": {
            "_id": "subj-002"
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": "$_id",
            "score": "$credits"
          }
        },
        {
          "$match": {
            "score": {
              "$not": {
                "$lt": 5
              }
            }
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": 1
          }
        }
      ],
      "B": [
        {
          "$match": {
            "_id": "subj-001"
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": "$_id",
            "score": "$credits"
          }
        },
        {
          "$match": {
            "score": {
              "$not": {
                "$lt": 5
              }
            }
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": 1
          }
        }
      ]
    }
  },
  {
    "$project": {
      "_id": 0,
      "datasets": [
        {
          "datasetId": "A",
          "rows": "$A"
        },
        {
          "datasetId": "B",
          "rows": "$B"
        }
      ]
    }
  },
  {
    "$unwind": "$datasets"
  },
  {
    "$replaceRoot": {
      "newRoot": "$datasets"
    }
  }
]);
