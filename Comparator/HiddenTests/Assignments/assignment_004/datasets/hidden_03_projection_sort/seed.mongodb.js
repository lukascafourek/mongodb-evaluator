db.students.drop();
db.students.insertMany([
  { name: "Third", email: "third@example.test", score: 91, phone: "+420000000003", address: "Sort Street 3", internalNotes: "projection trap", createdAt: "2026-01-03", debugOnly: true },
  { name: "First", email: "first@example.test", score: 99, phone: "+420000000001", address: "Sort Street 1", internalNotes: "projection trap", createdAt: "2026-01-01", debugOnly: true },
  { name: "Second", email: "second@example.test", score: 95, phone: "+420000000002", address: "Sort Street 2", internalNotes: "projection trap", createdAt: "2026-01-02", debugOnly: true },
  { name: "Boundary Included", email: "boundary-included@example.test", score: 90, phone: "+420000000004", address: "Sort Street 4", internalNotes: "projection trap", createdAt: "2026-01-04", debugOnly: true },
  { name: "Ignored", email: "ignored@example.test", score: 20, phone: "+420000000005", address: "Sort Street 5", internalNotes: "should not match", createdAt: "2026-01-05", debugOnly: true }
]);
