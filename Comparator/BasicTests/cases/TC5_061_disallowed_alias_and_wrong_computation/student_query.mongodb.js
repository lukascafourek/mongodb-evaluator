// The primary calculation is wrong; the secondary calculation has a disallowed alias.
db.subjects.aggregate([
  { $match: { _id: "subj-002" } },
  {
    $project: {
      _id: 0,
      id: "$_id",
      total: { $subtract: [{ $multiply: ["$credits", { $size: "$tags" }] }, 1] },
      otherDoubledCredits: { $multiply: ["$credits", 2] }
    }
  }
]);
