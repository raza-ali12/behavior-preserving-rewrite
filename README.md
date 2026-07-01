# Behavior-Preserving Rewrite

An RL environment that evaluates a coding model's ability to migrate one
implementation pattern to another while preserving exact observable
behavior. The task is a real day-to-day activity in production
codebases (library migrations, comprehension conversions, generator
refactors) that frontier models still get wrong at a measurable rate.

Every task pairs the model against a reference function. The verifier
runs both side by side on a broad input set and demands identical
outputs and identical exception types on every input. A structural AST
check enforces that the model actually did the requested refactor
rather than returning the original code.

## Quick start

```bash
pip install -e .
pip install pytest pytest-timeout
python -m pytest
```

Explore a task:

```bash
python -m behavior_rewrite_env.cli list
python -m behavior_rewrite_env.cli show task_001_comprehension
python -m behavior_rewrite_env.cli evaluate-gold
```

## What the environment ships with

- 8 refactor tasks split into train (4) and eval (4)
- A verifier with four checks: parse, oracle-leak scan, structural AST
  check, and behavioral equivalence run
- A gold solution and a partial solution for every task
- 7 adversarial cheat strategies used to prove the verifier is sound
- A capability ladder script that shows graded reward from noop to gold
- A leaderboard runner with deterministic baselines plus optional
  adapters for OpenAI, Anthropic, and OpenRouter
- A soundness receipt script that produces false-accept and false-reject
  numbers with Wilson 95% confidence intervals

## The 8 refactor tasks

| ID | Migration | Difficulty |
|----|-----------|-----------|
| task_001_comprehension | For-loop with append to list comprehension | easy |
| task_002_join | Loop plus string concat to `str.join` | easy-medium |
| task_003_enumerate | Manual counter to `enumerate` | easy-medium |
| task_004_recursion_to_iteration | Recursive call to iterative loop | medium |
| task_005_generator | Class-based iterator to generator function | medium-hard |
| task_006_for_else | `for-else` pattern to explicit flag | medium |
| task_007_reduce_to_loop | `functools.reduce` to explicit accumulator loop | medium |
| task_008_itertools_product | Nested for-loops to `itertools.product` | medium-hard |

## Scoring

`verify_solution` returns a `VerificationResult` with:

- `score` in `[0, 1]`: fraction of test inputs where the submitted
  function matched the reference on both return value and exception type
- `structural_pass`: whether the required AST nodes were present and
  the forbidden ones absent
- `oracle_leak_detected`: whether the submission tried to import the
  reference or read files that could bypass the rewrite
- `parse_error`: whether the submission was syntactically valid Python

A structural failure short-circuits to score 0. A submission that
returns the original code untouched will fail here because the
required construct (a comprehension, a `yield`, an `enumerate` call,
and so on) is missing or the forbidden one is present.

## Scripts

```bash
python scripts/soundness_receipt.py     # false-accept and false-reject rates with 95% CIs
python scripts/capability_ladder.py     # graded reward from noop to gold
python scripts/run_leaderboard.py       # baselines (add --include-real for API-backed)
```

`LEADERBOARD.md` is generated from the baseline run and shows the
verifier producing distinct scores for noop, partial, and gold
strategies without any API calls.

## Layout

```
behavior-preserving-rewrite/
  pyproject.toml
  README.md
  SANDBOX_MANIFEST.md
  LEADERBOARD.md
  src/behavior_rewrite_env/
    __init__.py
    types.py                    # TaskInstance dataclass
    environment.py              # load_environment() entry point
    verifier.py                 # parse, oracle scan, AST check, behavioral run
    cli.py                      # command line
    gold_solutions.py           # zero-false-reject anchor set
    partial_solutions.py        # capability-ladder mid-tier
    tasks/                      # 8 task definitions
    adversarial/cheats.py       # 7 cheat strategies
    leaderboard/adapters.py     # baseline plus real model adapters
    leaderboard/runner.py       # runner and reporting
  tests/
    test_environment.py
    test_correct_solutions.py   # gold solutions score 1.0
    test_verifier_soundness.py  # cheats never score 1.0
  scripts/
    soundness_receipt.py
    capability_ladder.py
    run_leaderboard.py
```
