db.books.find({price: {$lt: 40}}, {_id: 0, id: 1, price: 1});
