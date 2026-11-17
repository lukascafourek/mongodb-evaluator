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
        "$ne": "$group"
      }
    }
  },
  {
    "$project": {
      "_id": "$department",
      "total": {
        "$sum": "$assessment.components.weight"
      }
    }
  }
]);
