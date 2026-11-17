// Correct calculation; the total is returned under a disallowed alias.
db.subjects.aggregate([
  { $match: { _id: "subj-002" } },
  {
    $project: {
      _id: 0,
      id: "$_id",
      otherTotal: { $multiply: ["$credits", { $size: "$tags" }] },
      doubledCredits: { $multiply: ["$credits", 2] }
    }
  }
]);
