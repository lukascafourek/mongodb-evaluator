function totalStage() {
  return {$project: {_id: 0, total: {$multiply: ["$copies", "$price"]}}};
}
db.books.aggregate([{$match: {id: "D"}}, totalStage()]);
