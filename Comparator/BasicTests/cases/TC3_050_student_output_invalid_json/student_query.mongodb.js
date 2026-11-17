print(JSON.stringify(db.students.aggregate([
  {
    "$match": {
      "_id": "stu-2024-001"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id"
    }
  }
]).toArray()).slice(0, -2));
