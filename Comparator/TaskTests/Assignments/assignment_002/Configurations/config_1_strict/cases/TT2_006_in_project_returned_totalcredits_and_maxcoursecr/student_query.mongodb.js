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
      "_id": 0,
      "department": "$_id.department",
      "semester": "$_id.semester",
      "uniqueStudents": {
        "$sortArray": {
          "input": "$uniqueStudents",
          "sortBy": 1
        }
      },
      "averageGrade": 1,
      "enrollmentCount": 1,
      "totalCredits": "$totalCredits",
      "maxCourseCredits": "$maxCourseCredits"
    }
  },
  {
    "$sort": {
      "averageGrade": 1,
      "department": 1,
      "semester": 1
    }
  },
  {
    "$limit": 4
  }
]);
