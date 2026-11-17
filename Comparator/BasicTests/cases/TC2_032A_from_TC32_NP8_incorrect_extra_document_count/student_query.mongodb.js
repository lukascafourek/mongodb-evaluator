// Student query for this case.
// Case type: filter flaw
// Explanation: The student filters only by city and forgets the database-topic requirement, so extra Prague students are returned.

db.students.find(
  { "address.city": "Prague" },
  { _id: 0, studentNumber: 1 }
).sort({ studentNumber: 1 });
