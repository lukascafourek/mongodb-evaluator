db.students.find({
  "status": "active",
  "scores.0": {
    "$exists": true
  }
},
{
  "username": 1,
  "email": 1,
  "address.city": 1,
  "address.zip": 1
}).skip(1).limit(5);
