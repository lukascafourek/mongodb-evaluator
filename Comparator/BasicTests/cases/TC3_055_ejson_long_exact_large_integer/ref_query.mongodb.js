// Dataset-backed BSON Long calculation; the student's year supplies the low digit.
db.students.aggregate([
  { $match: { _id: "stu-2024-001" } },
  { $project: { _id: 0, id: "$_id", value: { $add: [NumberLong("9007199254740990"), "$study.year"] } } }
]);
