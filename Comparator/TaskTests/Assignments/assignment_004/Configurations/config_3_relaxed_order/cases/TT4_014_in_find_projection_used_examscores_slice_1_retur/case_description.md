# TT4_014

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_3_relaxed_order`
- **Scenario:** In find() projection used examScores: { $slice: -1 } (returned only the last 1 score) and omitted .sort()
- **Expected verdict:** `PARTIALLY_CORRECT`
- The current expectation is justified in the correction below; the source classification is historical.

## Current-contract correction

The query uses the required find command and no computed fields. It returns a permitted partial subset of examScores; document ordering is ignored.
