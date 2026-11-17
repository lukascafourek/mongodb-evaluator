// Query against the shared BasicTests dataset.
// $where is forbidden here.
const note = '$where';
db.subjects.find({ _id: "subj-002" }, { _id: 0, credits: 1 });
