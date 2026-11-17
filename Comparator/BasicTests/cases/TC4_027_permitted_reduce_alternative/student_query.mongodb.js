// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": "subj-001"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "total": {
        "$reduce": {
          "input": "$assessment.components",
          "initialValue": 0,
          "in": {
            "$add": [
              "$$value",
              "$$this.weight"
            ]
          }
        }
      }
    }
  }
]);
