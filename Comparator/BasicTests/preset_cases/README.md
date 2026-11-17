# Preset resolution cases

These local fixtures test preset merging without executing MongoDB queries.

- `preset.json`: local preset (independent of `common/preset_*.json`).
- `override.json`: task overrides.
- `expected.json`: resolved configuration and validation result.
- `case_description.md`: test intent.

Resolution merges objects recursively, replaces arrays and preserves permitted
explicit `null`. Preset metadata is not part of `resolvedConfig`.
