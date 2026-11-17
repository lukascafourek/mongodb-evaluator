// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "subj-001",
          "subj-002",
          "subj-003"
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
    "$limit": 2
  },
  {
    "$group": {
      "_id": null,
      "total": {
        "$sum": "$credits"
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "total": 1
    }
  }
]);
