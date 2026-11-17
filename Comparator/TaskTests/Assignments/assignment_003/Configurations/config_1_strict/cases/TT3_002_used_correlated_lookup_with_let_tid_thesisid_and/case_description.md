# TT3_002

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_1_strict`
- **Scenario:** Used correlated $lookup with let: { tid: "$thesisId" } and pipeline: [{ $match: { $expr: { $eq: ["$_id", "$$tid"] }, status: "approved" } }]
- **Expected verdict:** `CORRECT`
- **Interpretation:** This query requires MongoDB execution; the local oracle cannot evaluate this operation.
