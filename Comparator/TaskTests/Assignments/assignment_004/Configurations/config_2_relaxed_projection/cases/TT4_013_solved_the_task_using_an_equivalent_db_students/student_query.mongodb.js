db.students.aggregate([
  {
    "$match": {
      "status": "active",
      "gpa": {
        "$lte": 2
      },
      "certifications": {
        "$elemMatch": {
          "level": "Advanced",
          "score": {
            "$gte": 85
          }
        }
      }
    }
  },
  {
    "$project": {
      "_id": 1,
      "username": 1,
      "email": 1,
      "department": 1,
      "gpa": 1,
      "contact.city": 1,
      "contact.zip": 1,
      "examScores": {
        "$slice": [
          "$examScores",
          -2
        ]
      },
      "phone": 1
    }
  },
  {
    "$sort": {
      "gpa": 1,
      "username": 1
    }
  },
  {
    "$skip": 1
  },
  {
    "$limit": 4
  }
]);
