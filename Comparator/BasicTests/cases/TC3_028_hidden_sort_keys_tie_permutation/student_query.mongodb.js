// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "courseCode": {
        "$in": [
          "CTU-DBS-101",
          "CTU-AI-210",
          "CTU-MDB-201"
        ]
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$courseCode",
      "rank": "$credits"
    }
  },
  {
    "$sort": {
      "rank": 1,
      "id": -1
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": 1
    }
  }
]);
