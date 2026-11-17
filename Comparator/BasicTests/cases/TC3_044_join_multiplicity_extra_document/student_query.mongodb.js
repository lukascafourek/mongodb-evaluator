// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": "stu-2024-002"
    }
  },
  {
    "$lookup": {
      "from": "subjects",
      "localField": "enrollments.courseCode",
      "foreignField": "courseCode",
      "pipeline": [
        {
          "$sort": {
            "courseCode": 1
          }
        }
      ],
      "as": "courses"
    }
  },
  {
    "$set": {
      "firstCourse": {
        "$arrayElemAt": [
          "$courses",
          0
        ]
      }
    }
  },
  {
    "$unwind": "$courses"
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "course": {
        "code": "$firstCourse.courseCode",
        "title": "$firstCourse.title"
      }
    }
  }
]);
