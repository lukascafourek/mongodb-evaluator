# TT3_020

- **Task:** `TASK03_APPROVED_THESIS_LOOKUP`
- **Configuration:** `config_4_ambiguity_review`
- **Scenario:** In $project omitted username and thesis.title (returning only department, thesis.supervisor, reviewScores, averageReviewScore, totalPoints)
- **Expected verdict:** `PARTIALLY_CORRECT`
- **Issue adaptation:** Legacy issue classification: `AMBIGUOUS_ROW_MATCH`. Current issue codes: `MISSING_FIELD`.

## Current-contract evaluation

The identical Cybernetics rows have equivalent alternative pairings; this does not constitute material row ambiguity under R20. Although top-level projection is relaxed, `projection.paths.thesis` still requires `title` and `supervisor`. Omitting `thesis.title` is therefore a partial missing-field error.
