// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$facet": {
      "A": [
        {
          "$match": {
            "_id": "subj-003"
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": "$_id",
            "a": {
              "$size": "$prerequisites"
            },
            "b": {
              "$size": "$instructors"
            }
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": 1,
            "total": {
              "$multiply": [
                "$a",
                "$b"
              ]
            }
          }
        }
      ],
      "B": [
        {
          "$match": {
            "_id": "subj-003"
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": "$_id",
            "a": {
              "$size": "$tags"
            },
            "b": {
              "$size": "$instructors"
            }
          }
        },
        {
          "$project": {
            "_id": 0,
            "id": 1,
            "total": {
              "$multiply": [
                "$a",
                "$b"
              ]
            }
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
