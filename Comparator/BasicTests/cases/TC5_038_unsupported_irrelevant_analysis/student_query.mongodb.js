// Query against the shared BasicTests dataset.
function projection() {
  return {
  "$project": {
    "_id": 0,
    "id": "$_id",
    "value": "$credits"
  }
};
}
db.subjects.aggregate([{"$match":{"_id":"subj-002"}}, projection()]);
