// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "stu-2024-001",
          "stu-2024-020",
          "stu-2024-040"
        ]
      }
    }
  },
  {
    "$lookup": {
      "from": "subjects",
      "localField": "primaryCourseCode",
      "foreignField": "courseCode",
      "as": "courses"
    }
  },
  {
    "$unwind": {
      "path": "$courses",
      "preserveNullAndEmptyArrays": true
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "course": {
        "$cond": [
          {
            "$ifNull": [
              "$courses",
              false
            ]
          },
          {
            "code": "$courses.courseCode",
            "title": "$courses.title"
          },
          null
        ]
      }
    }
  },
  {
    "$sort": {
      "id": 1
    }
  }
]);
