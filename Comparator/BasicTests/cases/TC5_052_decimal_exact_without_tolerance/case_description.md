# TC5_052_decimal_exact_without_tolerance

Task: RULE_BSON_TYPES

A small Decimal128 difference remains incorrect without an explicit decimal tolerance; the automatic Double floor does not apply.

Expected verdict: `INCORRECT`
