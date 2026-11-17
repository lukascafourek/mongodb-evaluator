// Query against the shared BasicTests dataset.
db.students.aggregate([
  {
    "$match": {}
  },
  {
    "$sort": {
      "_id": 1
    }
  },
  {
    "$limit": 1
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id"
    }
  }
]);
