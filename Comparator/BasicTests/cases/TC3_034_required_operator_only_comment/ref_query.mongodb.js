// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "courseCode": "CTU-DBS-101"
    }
  },
  {
    "$unwind": "$assessment.components"
  },
  {
    "$group": {
      "_id": "$department",
      "total": {
        "$sum": "$assessment.components.weight"
      }
    }
  }
]);
