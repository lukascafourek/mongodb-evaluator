// Student query for this case.
// Case type: invalid query
// Explanation: The student submission is syntactically invalid and cannot produce a valid MongoDB result.

db.students.find({ "address.city": "Prague", $or: [ { interests: /database/i } ]  // missing closing brace and parenthesis

// Tests2 variant B: changed policy to forbid actually used command `find`
