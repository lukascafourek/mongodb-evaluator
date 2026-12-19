db.books.aggregate([
  {$project: {_id: 0, price: 1}},
  {$sort: {price: 1}}, {$skip: 1}, {$limit: 2}
]);
