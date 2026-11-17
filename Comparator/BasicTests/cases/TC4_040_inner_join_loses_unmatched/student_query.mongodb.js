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
    "$unwind": {
      "path": "$courses",
      "preserveNullAndEmptyArrays": false
    }
  },
  {
    "$sort": {
      "_id": 1,
      "courses.code": 1
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "course": {
        "$ifNull": [
          "$courses",
          null
        ]
      }
    }
  }
]);
