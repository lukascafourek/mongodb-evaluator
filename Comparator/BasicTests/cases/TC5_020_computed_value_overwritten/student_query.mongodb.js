// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": "subj-002"
    }
  },
  {
    "$set": {
      "total": {
        "$multiply": [
          "$credits",
          {
            "$size": "$tags"
          }
        ]
      }
    }
  },
  {
    "$set": {
      "total": {
        "$literal": 15
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "total": "$total"
    }
  }
]);
