db.students.drop();
db.students.insertMany([
  { name: "Boundary Ninety", email: "ninety@example.test", score: 90, cohort: "A" },
  { name: "Above Ninety", email: "above@example.test", score: 91, cohort: "A" },
  { name: "Top Ninety Five", email: "top@example.test", score: 95, cohort: "A" },
  { name: "Below Ninety", email: "below@example.test", score: 89, cohort: "A" },
  { name: "Null Score", email: "null-boundary@example.test", score: null, cohort: "B" },
  { name: "Missing Score", email: "missing-boundary@example.test", cohort: "B" }
]);
