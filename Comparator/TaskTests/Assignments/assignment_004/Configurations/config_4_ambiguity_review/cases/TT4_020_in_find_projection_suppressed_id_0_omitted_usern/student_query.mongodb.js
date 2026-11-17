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
  "_id": 0,
  "nonexistentField": 1
}).sort({"gpa": 1, "username": 1}).skip(1).limit(4);
