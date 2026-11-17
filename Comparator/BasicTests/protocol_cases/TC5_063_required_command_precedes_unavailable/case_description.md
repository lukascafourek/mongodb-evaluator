# TC5_063_required_command_precedes_unavailable

Task: RULE_VERDICT_PRIORITY (input protocol)

The student query is missing a mandatory $group stage that can be proven directly from source. Infrastructure prevents its execution but the independent command violation makes the verdict INCORRECT.

Expected verdict: `INCORRECT`

This case records `executionStatus=unavailable` as an independent diagnostic even though another proven error decides the final verdict. It is a protocol test, not a live MongoDB query fixture.
