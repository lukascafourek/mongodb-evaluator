// Query against the shared BasicTests dataset.
function stages() {
  return [
  {
    "$project": {
      "_id": 0,
      "id": "$_id",
      "total": {
        "$multiply": [
          "$credits",
          {
            "$size": "$tags"
          }
        ]
      }
    }
  }
];
}
db.subjects.aggregate([{"$match":{"_id":"subj-002"}}, ...stages()]);
