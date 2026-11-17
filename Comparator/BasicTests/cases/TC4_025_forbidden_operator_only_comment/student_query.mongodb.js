// A forbidden $function operator is mentioned in this comment only.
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
        "$sum": "$assessment.components.weight"
      }
    }
  }
]);
