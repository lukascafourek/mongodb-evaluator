db.students.drop();
db.students.insertMany([
  { name: "Valid High", email: "valid@example.test", score: 94, cohort: "A" },
  { name: "Null Score", email: "null@example.test", score: null, cohort: "A" },
  { name: "Missing Score", email: "missing@example.test", cohort: "B" },
  { name: "Low Score", email: "low@example.test", score: 12, cohort: "B" },
  { name: "String Score Trap", email: "string-score@example.test", score: "95", cohort: "C" }
]);
