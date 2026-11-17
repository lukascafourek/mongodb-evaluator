// Student query for this case.
db.subjects.aggregate([
  { $match: { "schedule.labs.0": { $exists: true } } },
  {
    $group: {
      _id: "$schedule.campus",
      courseCount: { $sum: 1 },
      averageCredits: { $avg: "$credits" },
      courses: { $push: { courseCode: "$courseCode", title: "$title", credits: "$credits" } }
    }
  },
  {
    $project: {
      _id: 0,
      campus: "$_id",
      courseCount: 1,
      courses: { $slice: ["$courses", 1] }
    }
  },
  { $sort: { courseCount: -1, campus: 1 } }
]).toArray()
  .map((row) => ({ ...row, tests2ExtraField: "extra-for-tests2" }));

// Tests2 variant B: added `tests2ExtraField` to matched subject documents to force an additional EXTRA_FIELD issue
