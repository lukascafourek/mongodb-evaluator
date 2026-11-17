# TT4_009

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_1_strict`
- **Scenario:** In find() filter wrote "certifications.level": "Advanced", "certifications.score": { $gte: 85 } without $elemMatch
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `MISSING_ELEMMATCH_ARRAY_FILTER (certifications), EXTRA_DOCUMENT (veselal), MISSING_DOCUMENT (dvorakm)`. Current issue codes: `WRONG_DOCUMENT_SET`, `EXTRA_DOCUMENT`, `MISSING_DOCUMENT`.
