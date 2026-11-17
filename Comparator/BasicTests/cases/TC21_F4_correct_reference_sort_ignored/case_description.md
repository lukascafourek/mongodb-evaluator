# TC21_F4_correct_reference_sort_ignored. Reference query sorts, but task does not require order

Task: F4

The reference query uses `.sort({ firstName: 1, studentNumber: 1 })`, but the task text does not ask for sorted output. Therefore the comparator config ignores top-level order.

Expected verdict: `CORRECT`
