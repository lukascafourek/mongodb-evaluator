db.students.drop();
db.students.insertMany([
  {
    "name": "Anna Prague",
    "address": {
      "city": "Prague",
      "street": "Main",
      "house": "10",
      "zip": "11000",
      "country": "CZ"
    },
    "email": "anna@example.test"
  },
  {
    "name": "Boris Prague",
    "address": {
      "city": "Prague",
      "street": "River",
      "house": "22",
      "zip": "12000",
      "country": "CZ"
    },
    "email": "boris@example.test"
  },
  {
    "name": "Cyril Brno",
    "address": {
      "city": "Brno",
      "street": "Main",
      "house": "10",
      "zip": "60200",
      "country": "CZ"
    },
    "email": "cyril@example.test"
  },
  {
    "name": "Dana Prague",
    "address": {
      "city": "Prague",
      "street": "Hill",
      "house": "3",
      "country": "CZ"
    },
    "email": "dana@example.test"
  },
  {
    "name": "Eva Plzen",
    "address": {
      "city": "Plzen",
      "street": "Square",
      "house": "5"
    },
    "email": "eva@example.test"
  }
]);
