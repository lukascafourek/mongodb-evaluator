# TT2_015

- **Task:** `TASK02_COMPLETED_ENROLLMENT_GROUPS`
- **Configuration:** `config_1_strict`
- **Scenario:** Used $unwind: { path: "$enrollments", preserveNullAndEmptyArrays: true } and omitted post-unwind filter on completed: true
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `EXTRA_DOCUMENT`. Current issue codes: `EXTRA_DOCUMENT`.
- **MongoDB fixture correction:** The preserved empty-enrollment group contains `creditSummary.maxCourseCredits: null`.
