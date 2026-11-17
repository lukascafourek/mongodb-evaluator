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
    "$project": {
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
      "averageGrade": 1,
      "enrollmentCount": {
        "$size": "$uniqueStudents"
      }
    }
  },
  {
    "$sort": {
      "averageGrade": 1
    }
  },
  {
    "$limit": 4
  }
]);
