# TT4_002

- **Task:** `TASK04_ADVANCED_CERTIFICATION_FIND`
- **Configuration:** `config_1_strict`
- **Scenario:** In find() filter used explicit $and: [{ status: "active" }, { gpa: { $lte: 2.0 } }, { certifications: { $elemMatch: ... } }] and nested projection contact: { city: 1, zip: 1 }
- **Expected verdict:** `CORRECT`
