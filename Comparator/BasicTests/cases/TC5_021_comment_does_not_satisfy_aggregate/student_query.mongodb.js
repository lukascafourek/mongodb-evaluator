// Query against the shared BasicTests dataset.
// aggregate is mentioned in a comment, not invoked.
db.subjects.find({ _id: "subj-002" }, { _id: 0, credits: 1 });
