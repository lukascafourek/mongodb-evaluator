db.students.drop();
db.students.insertMany([
  { name: "Ada Lovelace", email: "ada@example.test", score: 98, cohort: "A" },
  { name: "Grace Hopper", email: "grace@example.test", score: 91, cohort: "A" },
  { name: "Alan Turing", email: "alan@example.test", score: 88, cohort: "B" },
  { name: "Katherine Johnson", email: "katherine@example.test", score: 73, cohort: "B" }
]);
