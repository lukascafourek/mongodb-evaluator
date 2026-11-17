// Query against the shared BasicTests dataset.
db.subjects.aggregate([
  {
    "$match": {
      "_id": "subj-001"
    }
  },
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "schedule": {
        "steps": {
          "$reverseArray": "$tags"
        },
        "labels": {
          "$reverseArray": "$semesterOffered"
        }
      }
    }
  }
]);
