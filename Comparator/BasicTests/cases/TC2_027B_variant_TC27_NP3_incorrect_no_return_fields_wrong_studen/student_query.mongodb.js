// Student query for this case.
// Case type: filter flaw
// Explanation: The student uses Prague instead of Brno, so the visible rows are wrong even though the count is the same.

db.students.find(
  { "address.city": "Prague" },
  { _id: 0, studentNumber: 1, firstName: 1 }
).sort({ studentNumber: 1 }).limit(2);

// Tests2 variant B: changed policy to forbid actually used command `find`
