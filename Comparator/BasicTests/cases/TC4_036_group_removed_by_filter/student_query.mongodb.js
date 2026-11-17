// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "subj-001",
          "subj-002",
          "subj-005",
          "subj-007",
          "subj-008",
          "subj-009"
        ]
      }
    }
  },
  {
    "$match": {
      "department": "Department of Computer Science"
    }
  },
  {
    "$group": {
      "_id": {
        "department": "$department",
        "level": "$level"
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
      "level": "$_id.level",
      "count": "$count"
    }
  },
  {
    "$sort": {
      "department": 1,
      "level": 1
    }
  }
]);
