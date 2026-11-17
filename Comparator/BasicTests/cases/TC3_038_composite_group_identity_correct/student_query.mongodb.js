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
      "_id": {
        "department": "$department",
        "semester": "$semesterOffered"
      },
      "count": {
        "$sum": 1
      }
    }
  },
  {
    "$project": {
      "_id": 0,
      "department": "$_id.department",
      "semester": "$_id.semester",
      "count": 1
    }
  },
  {
    "$sort": {
      "semester": -1,
      "department": 1
    }
  }
]);
