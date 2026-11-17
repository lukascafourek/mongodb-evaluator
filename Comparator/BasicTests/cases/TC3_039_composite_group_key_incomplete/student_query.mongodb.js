// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "courseCode": {
        "$in": [
          "CTU-DBS-101",
          "CTU-MDB-201",
          "CTU-PRG-100"
        ]
      }
    }
  },
  {
    "$unwind": "$semesterOffered"
  },
  {
    "$group": {
      "_id": "$department",
      "count": {
        "$sum": 1
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "department": "$_id",
      "count": 1
    }
  }
]);
