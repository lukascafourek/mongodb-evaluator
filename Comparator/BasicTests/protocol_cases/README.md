# Input protocol cases

Each case has `input.json`, `expected.json` and `case_description.md`.
They validate input/execution metadata, not live shared-dataset queries.

- `TC5_039`: required execution unavailable.
- `TC5_040`: invalid input missing a snapshot.
- `TC5_062`: reference error takes priority (`CONFIG_ERROR`).
- `TC5_063`: proven missing command takes priority (`INCORRECT`).

Unavailable required execution is still recorded with
`EVALUATION_UNAVAILABLE`.
