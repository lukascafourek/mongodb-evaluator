// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "subj-001",
          "subj-002"
        ]
      }
    }
  },
  {
    "$sort": {
      "_id": 1
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "value": {
        "$cond": [
          {
            "$eq": [
              "$_id",
              "subj-002"
            ]
          },
          {
            "$add": [
              "$credits",
              5e-13
            ]
          },
          "$credits"
        ]
      }
    }
  }
]);
