# TT1_082

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_3_relaxed_order`
- **Scenario:** Completely omitted $sort stage in query (documents returned in natural collection order)
- **Expected verdict:** `CORRECT`

Under `order.mode: ignore`, the stored document set is accepted with `ACCEPTABLE_ORDER_DIFFERENCE` (weight 1). This does not establish query equivalence across collection insertion orders because `$skip` and `$limit` are present.
