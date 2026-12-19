db.books.aggregate([
  {$match: {id: "A"}},
  {$project: {_id: 0, id: 1,
    chapters: {$reverseArray: "$chapters"},
    ratings: {$slice: ["$ratings", 2]}}}
]);
