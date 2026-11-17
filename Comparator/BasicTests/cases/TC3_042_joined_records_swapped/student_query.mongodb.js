// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {
      "_id": {
        "$in": [
          "stu-2024-020",
          "stu-2024-040"
        ]
      }
    }
  },
  {
    "$set": {
      "joinCode": {
        "$switch": {
          "branches": [
            {
              "case": {
                "$eq": [
                  "$primaryCourseCode",
                  "CTU-MDB-201"
                ]
              },
              "then": "CTU-DBS-101"
            },
            {
              "case": {
                "$eq": [
                  "$primaryCourseCode",
                  "CTU-DBS-101"
                ]
              },
              "then": "CTU-MDB-201"
            }
          ],
          "default": "$primaryCourseCode"
        }
      }
    }
  },
  {
    "$lookup": {
      "from": "subjects",
      "localField": "joinCode",
      "foreignField": "courseCode",
      "as": "courses"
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
        "code": "$courses.courseCode",
        "title": "$courses.title"
      }
    }
  },
  {
    "$sort": {
      "id": 1
    }
  }
]);
