# TC4_049_random_sample_manual_review

Task: RULE_NONDETERMINISM

Independent one-row samples from three eligible students may return different IDs; the configured nondeterminism policy requests manual review.

The task samples one student from three real records in the shared dataset. The result files illustrate two possible outcomes, not identities that must be selected on every execution. This scenario checks the manual-review policy, not sampling probabilities.

Expected verdict: `NEEDS_REVIEW`
