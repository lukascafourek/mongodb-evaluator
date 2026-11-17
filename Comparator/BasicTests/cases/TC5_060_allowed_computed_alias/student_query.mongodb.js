// Correct calculation; the alias permittedTotal is explicitly allowed.
db.subjects.aggregate([
  { $match: { _id: "subj-002" } },
  {
    $project: {
      _id: 0,
      id: "$_id",
      permittedTotal: { $multiply: ["$credits", { $size: "$tags" }] },
      doubledCredits: { $multiply: ["$credits", 2] }
    }
  }
]);
