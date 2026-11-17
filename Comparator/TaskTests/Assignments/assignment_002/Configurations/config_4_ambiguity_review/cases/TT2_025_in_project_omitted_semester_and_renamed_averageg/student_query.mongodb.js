db.students.aggregate([
  {
    "$match": {
      "studyProgram": "Master"
    }
  },
  {
    "$unwind": "$enrollments"
  },
  {
    "$match": {
      "enrollments.completed": true
    }
  },
  {
    "$group": {
      "_id": {
        "department": "$department",
        "semester": "$enrollments.semester"
      },
      "totalCredits": {
        "$sum": "$enrollments.credits"
      },
      "maxCourseCredits": {
        "$max": "$enrollments.credits"
      },
      "uniqueStudents": {
        "$addToSet": "$username"
      },
      "averageGrade": {
        "$avg": "$enrollments.grade"
      },
      "enrollmentCount": {
        "$sum": 1
      }
    }
  },
  {
    "$sort": {
      "averageGrade": 1,
      "_id.department": 1,
      "_id.semester": 1
    }
  },
  {
    "$project": {
      "_id": 0,
      "department": "$_id.department",
      "creditSummary": {
        "totalCredits": "$totalCredits",
        "maxCourseCredits": "$maxCourseCredits"
      },
      "uniqueStudents": {
        "$sortArray": {
          "input": "$uniqueStudents",
          "sortBy": 1
        }
      },
      "val1": "$averageGrade",
      "val2": "$enrollmentCount"
    }
  },
  {
    "$limit": 4
  }
]);
