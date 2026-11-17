// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": "stu-2024-017"
    }
  },
  {
    "$lookup": {
      "from": "students",
      "pipeline": [
        {
          "$match": {
            "_id": {
              "$in": [
                "stu-2024-017",
                "stu-2024-039"
              ]
            }
          }
        },
        {
          "$sort": {
            "_id": 1
          }
        },
        {
          "$project": {
            "_id": 0,
            "title": "$thesis.title"
          }
        }
      ],
      "as": "theses"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "thesis": {
        "$filter": {
          "input": "$theses",
          "as": "thesis",
          "cond": {
            "$eq": [
              "$$thesis.title",
              "Missing"
            ]
          }
        }
      }
    }
  }
]);
