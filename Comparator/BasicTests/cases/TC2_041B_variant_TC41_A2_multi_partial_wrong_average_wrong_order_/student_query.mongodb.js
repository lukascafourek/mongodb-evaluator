// Student query for this case.
db.subjects.aggregate([
  { $match: { semesterOffered: "summer" } },
  { $group: { _id: "$faculty", subjectCount: { $sum: 1 }, averageCredits: { $avg: "$credits" } } },
  { $project: { _id: 1, faculty: "$_id", subjectCount: 1, averageCredits: { $trunc: "$averageCredits" } } },
  { $sort: { subjectCount: 1, faculty: 1 } }
]).toArray()
  .map((row) => ({ ...row, tests2ExtraField: "extra-for-tests2" }));

// Tests2 variant B: added `tests2ExtraField` to matched subject documents to force an additional EXTRA_FIELD issue
