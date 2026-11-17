// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "stu-2024-003",
          "stu-2024-025"
        ]
      }
    }
  },
  {
    "$lookup": {
      "from": "subjects",
      "let": {
        "codes": {
          "$ifNull": [
            "$completedCourseCodes",
            []
          ]
        }
      },
      "pipeline": [
        {
          "$match": {
            "$expr": {
              "$in": [
                "$courseCode",
                "$$codes"
              ]
            }
          }
        },
        {
          "$sort": {
            "courseCode": 1
          }
        },
        {
          "$limit": 1
        },
        {
          "$project": {
            "_id": 0,
            "code": "$courseCode"
          }
        }
      ],
      "as": "courses"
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
      "id": "$_id",
      "courses": "$courses"
    }
  }
]);
