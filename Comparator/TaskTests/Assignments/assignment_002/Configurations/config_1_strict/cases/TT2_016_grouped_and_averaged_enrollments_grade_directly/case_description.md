# TT2_016

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** Grouped and averaged enrollments.grade directly in $group without deconstructing the array via $unwind
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `MISSING_MANDATORY_COMMAND ($unwind)`. Current issue codes: `REQUIRED_COMMAND_MISSING`.
- **MongoDB fixture correction:** Grouping array-valued enrollment expressions without `$unwind` produces `semester: []` and `creditSummary.maxCourseCredits: []` for the empty-enrollment group.

- **Reproducible output ordering:** Two groups tie when sorting the
  array-valued `semester` in ascending order. Sorting by both `semester`
  and the array `uniqueStudents` is invalid in MongoDB (parallel arrays).
  The query therefore derives scalar `_fixtureSortStudent` from the first
  entry in the already sorted `uniqueStudents` array. It breaks the tie
  without changing the selected groups. The helper field is removed after
  the limit. This does not fix the missing `$unwind` error or change the
  expected INCORRECT verdict.
