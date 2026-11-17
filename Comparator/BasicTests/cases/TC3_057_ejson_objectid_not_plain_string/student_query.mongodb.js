// Convert the BSON ObjectId produced by the same dataset-backed query to a string.
db.students.aggregate([
  { $match: { _id: "stu-2024-001" } },
  { $set: { value: ObjectId("507f1f77bcf86cd799439011") } },
  { $project: { _id: 0, id: "$_id", value: { $toString: "$value" } } }
]);
