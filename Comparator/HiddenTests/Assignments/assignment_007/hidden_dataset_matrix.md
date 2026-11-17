# assignment_007 Hidden Dataset Matrix

Task: find students who live in Prague and show mailing street and house number. Exact nesting is flexible by config.

| dataset | protects | expected mutant kills |
| --- | --- | --- |
| hidden_01_null_missing_address | Missing/null address and missing nested leaves. | remove city filter, wrong leaf value where applicable |
| hidden_02_wrong_city_trap | Same street/house in Prague and Brno. | wrong city, remove city filter, wrong leaf value |
| hidden_03_ambiguous_flattening | address and mailingAddress can share leaf names. | ambiguity is documented here and covered directly by Tests2 TC2_055D |

This assignment demonstrates flexible projection/shape, not strict required address leaf validation. Mutants that only remove a non-essential leaf can be equivalent under projection.ignore and are excluded from the non-equivalent denominator.
