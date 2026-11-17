# TC34. Forbidden deprecated command with correct visible result

The reference query solves the task with a current aggregation pipeline.

The student query also returns the correct visible result, but it uses `mapReduce`, which is forbidden by this task policy. This tests that command policy can override result correctness.
