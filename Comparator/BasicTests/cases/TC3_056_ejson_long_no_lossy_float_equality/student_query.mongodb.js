// Off-by-one BSON Long calculation over the shared student record.
db.students.aggregate([
  { $match: { _id: "stu-2024-001" } },
  { $project: { _id: 0, id: "$_id", value: { $subtract: [{ $add: [NumberLong("9007199254740990"), "$study.year"] }, NumberLong("1")] } } }
]);
