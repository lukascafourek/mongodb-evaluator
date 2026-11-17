// Query against the shared BasicTests dataset.
// The sampled record is outside the three eligible IDs, so the violation is reproducible.
db.students.aggregate([
  { "$match": { "_id": "stu-2024-004" } },
  { "$sample": { "size": 1 } },
  { "$project": { "_id": 0, "id": "$_id" } }
]);
