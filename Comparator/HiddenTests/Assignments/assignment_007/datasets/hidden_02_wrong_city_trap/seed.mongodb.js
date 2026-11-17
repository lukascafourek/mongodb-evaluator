db.students.drop();
db.students.insertMany([
  {
    "name": "Prague One",
    "address": {
      "city": "Prague",
      "street": "Shared",
      "house": "1"
    },
    "email": "p1@example.test"
  },
  {
    "name": "Brno Same",
    "address": {
      "city": "Brno",
      "street": "Shared",
      "house": "1"
    },
    "email": "b1@example.test"
  },
  {
    "name": "Prague Two",
    "address": {
      "city": "Prague",
      "street": "Oak",
      "house": "8"
    },
    "email": "p2@example.test"
  },
  {
    "name": "Brno Two",
    "address": {
      "city": "Brno",
      "street": "Oak",
      "house": "8"
    },
    "email": "b2@example.test"
  },
  {
    "name": "Prague Three",
    "address": {
      "city": "Prague",
      "street": "Lake",
      "house": "14"
    },
    "email": "p3@example.test"
  }
]);
