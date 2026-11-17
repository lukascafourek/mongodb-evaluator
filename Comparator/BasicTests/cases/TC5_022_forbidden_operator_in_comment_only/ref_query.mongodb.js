// Query against the shared BasicTests dataset.
db.subjects.find({ _id: "subj-002" }, { _id: 0, credits: 1 });
