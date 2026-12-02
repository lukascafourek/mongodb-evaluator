# MongoDB runtime

Install the [evaluation dependencies](../evaluation/README.md) and start Docker. Run from the repository root:

```sh
python -m Comparator.evaluation --live Comparator/BasicTests/cases/TC01_F1_correct_exact_reference_shape
python -m Comparator.evaluation --all --live
python -m Comparator.evaluation --all --live --shared-containers
COMPARATOR_LIVE_TEST=1 python Comparator/tests/run_tests.py --suite runtime
python Comparator/tests/run_tests.py --suite runtime --shared-containers
```

Testcontainers starts two seeded instances of the same MongoDB 8.0 image. Shared mode reuses the pair and checks both states against the initial baseline before each case.

Runtime tests cover permissions, limits, deadlines and cleanup in the local prototype, not multi-user deployment security.
