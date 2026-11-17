// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "courseCode": "CTU-DBS-101"
    }
  },
  {
    "$match": {
      "note": {
        "$ne": "$function"
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "category": "$department",
      "amount": "$credits"
    }
  }
]);
