db.students.drop();
db.students.insertMany([
  {
    "name": "Missing Address",
    "email": "missing@example.test"
  },
  {
    "name": "Null Address",
    "address": null,
    "email": "null@example.test"
  },
  {
    "name": "Missing City",
    "address": {
      "street": "Blind",
      "house": "1"
    },
    "email": "city@example.test"
  },
  {
    "name": "Missing Street",
    "address": {
      "city": "Prague",
      "house": "2"
    },
    "email": "street@example.test"
  },
  {
    "name": "Missing House",
    "address": {
      "city": "Prague",
      "street": "Only"
    },
    "email": "house@example.test"
  },
  {
    "name": "Valid Prague",
    "address": {
      "city": "Prague",
      "street": "Valid",
      "house": "7"
    },
    "email": "valid@example.test"
  },
  {
    "name": "Other City",
    "address": {
      "city": "Ostrava",
      "street": "Valid",
      "house": "7"
    },
    "email": "other@example.test"
  }
]);
