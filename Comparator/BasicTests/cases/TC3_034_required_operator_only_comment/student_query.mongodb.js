// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "courseCode": "CTU-DBS-101"
    }
  },
  // { $group: { _id: "$department", total: { $sum: "$assessment.components.weight" } } },
  {
    "$project": {
      "_id": "$department",
      "total": {
        "$sum": "$assessment.components.weight"
      }
    }
  }
]);
