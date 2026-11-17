# TT1_130

- **Task:** `TASK01_ACTIVE_STUDENT_SCORES`
- **Configuration:** `config_1_strict`
- **Scenario:** Filtering was performed outside $match and an empty stage { $match: {} } (or a commented-out $match) was inserted into the pipeline only to satisfy mandatoryCommands
- **Expected verdict:** `INCORRECT`
- **Issue adaptation:** Legacy issue classification: `NO_OP_PIPELINE_STAGE ($match)`. Current issue codes: `REQUIRED_COMMAND_MISSING`.

## Current-contract evaluation

An empty `$match` is the only `$match` stage. The actual selection is carried out by `$redact`, so the output remains identical to the reference. Under R12, an ineffective required stage must not count as fulfilling the effective `$match` requirement. The case expects `REQUIRED_COMMAND_MISSING`, not a document-set error. This is a structural comparator test: a parser that checks only the presence of a `$match` token will not implement the intended rule.
