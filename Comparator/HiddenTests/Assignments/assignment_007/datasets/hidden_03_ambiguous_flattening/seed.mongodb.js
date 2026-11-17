db.students.drop();
db.students.insertMany([
  {
    "name": "Ambiguous Prague",
    "address": {
      "city": "Prague",
      "street": "Twin",
      "house": "1"
    },
    "mailingAddress": {
      "street": "Twin",
      "house": "1"
    },
    "email": "amb@example.test"
  },
  {
    "name": "Unique Prague",
    "address": {
      "city": "Prague",
      "street": "Solo",
      "house": "2"
    },
    "mailingAddress": {
      "street": "Elsewhere",
      "house": "9"
    },
    "email": "solo@example.test"
  },
  {
    "name": "Not Prague",
    "address": {
      "city": "Brno",
      "street": "Twin",
      "house": "1"
    },
    "mailingAddress": {
      "street": "Twin",
      "house": "1"
    },
    "email": "not@example.test"
  }
]);
