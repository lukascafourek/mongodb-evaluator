# TT4_004

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_1_strict`
- **Scenario:** In find() projection used exclusion { status: 0, phone: 0, certifications: 0 } instead of explicit inclusion (leaving contact.office in output)
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `FIND_PROJECTION_EXCLUSION_INSTEAD_OF_INCLUSION (contact.office)`. Current issue codes: `EXTRA_FIELD`.
