// Student query for this case.
// Case type: policy flaw
// Explanation: The student computes the correct count without using aggregation, while the policy requires aggregation.

[
  {
    activeSummerStudentCount: db.students.countDocuments({
      $or: [
        {
          enrollments: {
            $elemMatch: {
              status: "enrolled",
              courseCode: { $in: ["CTU-DBS-101", "CTU-MDB-201", "CTU-NLP-330", "CTU-WEB-150", "CTU-STA-220", "CTU-CYB-240", "CTU-SWE-260", "CTU-ROB-280", "CTU-DSG-290", "CTU-ETH-130", "CTU-PM-200", "CTU-LAW-110"] }
            }
          }
        },
        {
          $expr: {
            $cond: [
              { $eq: [{ $type: "$enrollments" }, "object"] },
              {
                $and: [
                  { $eq: ["$enrollments.status", "enrolled"] },
                  { $in: ["$enrollments.courseCode", ["CTU-DBS-101", "CTU-MDB-201", "CTU-NLP-330", "CTU-WEB-150", "CTU-STA-220", "CTU-CYB-240", "CTU-SWE-260", "CTU-ROB-280", "CTU-DSG-290", "CTU-ETH-130", "CTU-PM-200", "CTU-LAW-110"]] }
                ]
              },
              false
            ]
          }
        }
      ]
    })
  }
];

// Tests2 variant B: changed policy to forbid actually used command `countDocuments`
