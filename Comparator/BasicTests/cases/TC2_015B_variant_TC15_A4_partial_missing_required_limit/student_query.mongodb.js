// Student query for this case.
// Case type: limit and projection flaws
// Explanation: The student computes the correct ordering but forgets the required top-1 limit and adds an extra result field.

db.subjects.aggregate([
  { $project: { _id: 0, courseCode: 1, title: 1, faculty: 1, assessmentComponentCount: { $size: "$assessment.components" } } },
  { $sort: { assessmentComponentCount: -1, courseCode: 1 } }
]).toArray()
  .map((row) => ({ ...row, tests2ExtraField: "extra-for-tests2" }));

// Tests2 variant B: added `tests2ExtraField` to matched subject documents to force an additional EXTRA_FIELD issue
