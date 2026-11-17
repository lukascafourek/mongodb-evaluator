// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "subj-001",
          "subj-007"
        ]
      }
    }
  },
  {
    "$group": {
      "_id": "$faculty",
      "subjectCount": {
        "$sum": 1
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "faculty": "$_id",
      "countA": "$subjectCount",
      "countB": "$subjectCount"
    }
  }
]);
