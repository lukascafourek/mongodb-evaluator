# TT3_003

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** Filtered non-empty joined array via $match: { "thesis.status": "approved" } and unwrapped in $project using $first: "$thesis" (or $arrayElemAt) instead of $unwind
- **Expected verdict:** `CORRECT`
- **Query fixture correction:** A `$let` expression extracts the first joined thesis object before selecting its fields; the result remains a scalar `thesis` object as required by this correct alternative.
- **MongoDB fixture correction:** Inside `$let`, joined fields must use `$$joined.title` and `$$joined.supervisor`; a single `$` instead resolves nonexistent root fields and yields `{}`.
