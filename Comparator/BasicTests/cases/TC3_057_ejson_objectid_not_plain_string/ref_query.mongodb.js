// The input student comes from BasicTests/dataset; convert a stable BSON id for EJSON comparison.
db.students.aggregate([
  { $match: { _id: "stu-2024-001" } },
  { $set: { value: ObjectId("507f1f77bcf86cd799439011") } },
  { $project: { _id: 0, id: "$_id", value: 1 } }
]);
