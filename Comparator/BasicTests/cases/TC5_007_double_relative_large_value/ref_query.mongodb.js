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
        "$toDouble": {
          "$multiply": [
            "$credits",
            200000000000
          ]
        }
      }
    }
  }
], { promoteValues: false });
