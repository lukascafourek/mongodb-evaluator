# TC22_F5_correct_reference_sort_ignored. Reference query sorts by courseCode, but task does not require order

Task: F5

The reference query uses `.sort({ courseCode: 1 })`, but the task text does not require sorted output. Top-level order is ignored.

Expected verdict: `CORRECT`
