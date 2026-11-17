// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": "subj-001"
    }
  },
  {
    "$lookup": {
      "from": "subjects",
      "pipeline": [
        {
          "$match": {
            "_id": "subj-001"
          }
        },
        {
          "$project": {
            "_id": 0,
            "total": {
              "$sum": "$assessment.components.weight"
            }
          }
        }
      ],
      "as": "summary"
    }
  },
  {
    "$unwind": "$summary"
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "total": "$summary.total"
    }
  }
]);
