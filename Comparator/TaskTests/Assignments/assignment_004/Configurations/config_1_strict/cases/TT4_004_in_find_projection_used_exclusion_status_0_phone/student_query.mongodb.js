db.students.find({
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
},
{
  "status": 0,
  "phone": 0,
  "certifications": 0
}).sort({"gpa": 1, "username": 1}).skip(1).limit(4);
