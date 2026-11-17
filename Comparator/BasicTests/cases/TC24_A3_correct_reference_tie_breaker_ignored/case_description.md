# TC24_A3_correct_reference_tie_breaker_ignored. Reference query has courseCode tie-breaker, but task only requires frequency order

Task: A3

The reference pipeline sorts by `passedCount` descending and `courseCode` ascending. The task says only to sort the most frequently completed subjects first, so order among equal `passedCount` rows is not graded.

Expected verdict: `CORRECT`
