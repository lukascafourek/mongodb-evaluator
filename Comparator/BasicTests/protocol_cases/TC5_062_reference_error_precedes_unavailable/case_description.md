# TC5_062_reference_error_precedes_unavailable

Task: RULE_EXECUTION_AVAILABILITY (input protocol)

A trusted parser proves the reference query is invalid while the student execution is unavailable. The reference error takes priority over missing student execution evidence.

Expected verdict: `CONFIG_ERROR`

This case records `executionStatus=unavailable` as an independent diagnostic even though another proven error decides the final verdict. It is a protocol test, not a live MongoDB query fixture.
