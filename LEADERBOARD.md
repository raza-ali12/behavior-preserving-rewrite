# Leaderboard

Evaluated across all 8 tasks (train + eval splits).
Ranking is by the lower bound of the bootstrap 95% mean-score interval.

## Aggregate scores

| Rank | Model | Kind | Mean | 95% CI (bootstrap) | Full-solves | Wilson CI on solve-rate |
| ---: | :---- | :--- | ---: | :----------------- | ----------: | :---------------------- |
| 1 | gold-baseline | baseline | 1.000 | [1.000, 1.000] | 8/8 | [0.676, 1.000] |
| 2 | partial-baseline | baseline | 0.629 | [0.475, 0.782] | 0/8 | [0.000, 0.324] |
| 3 | noop-baseline | baseline | 0.000 | [0.000, 0.000] | 0/8 | [0.000, 0.324] |

## Per-task breakdown

| Model | task_001_comprehension | task_002_join | task_003_enumerate | task_004_recursion_to_iteration | task_005_generator | task_006_for_else | task_007_reduce_to_loop | task_008_itertools_product |
| :---- | ---:| ---:| ---:| ---:| ---:| ---:| ---:| ---:|
| noop-baseline | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| partial-baseline | 0.82 | 0.95 | 0.53 | 0.87 | 0.23 | 0.67 | 0.47 | 0.50 |
| gold-baseline | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
