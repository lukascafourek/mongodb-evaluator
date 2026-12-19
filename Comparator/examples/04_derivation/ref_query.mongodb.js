db.books.aggregate([
  {$match: {id: "D"}},
  {$project: {_id: 0, total: {$multiply: ["$price", "$copies"]}}}
]);
