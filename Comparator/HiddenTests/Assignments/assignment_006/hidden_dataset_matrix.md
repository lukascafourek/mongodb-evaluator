# assignment_006 Hidden Dataset Matrix

Task: find any five students enrolled in the database systems elective, returning name, email, and points earned.

| dataset | protects | expected mutant kills |
| --- | --- | --- |
| hidden_01_many_matching | More than five matching rows with different insertion order. | all non-equivalent mutants |
| hidden_02_wrong_base_set_trap | Similar elective names and high-scoring non-matches. | wrong filter, remove filter, missing limit, projection mutants |
| hidden_03_null_missing_electives | Null, missing, empty, and non-matching elective values. | weak membership/filter mutants |

This assignment demonstrates unorderedLimit with explicit reference_full_query evidence; it is not an identity-check assignment.
