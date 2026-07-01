# Sandbox Manifest

This document describes how submitted code is executed and what limits
apply. It is written to be honest about the current scaffold and about
the upgrades that would be reasonable next steps.

## Runtime

- Python 3.9 or later
- Only the Python standard library is required at runtime
- Development dependencies: `pytest`, `pytest-timeout`

## Isolation model

Each submitted rewrite runs in a **fresh subprocess** launched from the
main verifier process. The subprocess has:

- A dedicated temp directory that is destroyed after the run
- No network calls performed by the harness
- `PYTHONDONTWRITEBYTECODE=1` set so no bytecode caches leak between runs

The reference function and the submitted function are both `exec`'d
into isolated `globals()` dicts inside the subprocess, so they cannot
touch each other's names. Every test input is a Python expression
string that is `eval`'d fresh once per side, so stateful inputs like
iterators, generators, and lambdas produce independent instances for
the reference call and the submitted call.

## Timeout

Each task instance has `timeout_seconds` (default 30). The subprocess
is killed by `subprocess.run`'s timeout if it does not finish. Timed
out runs count as a score of zero for that submission.

## Determinism

- No RNG seeding required: the tasks are pure functions
- Bootstrap intervals used by the leaderboard are seeded (`seed=42`) so
  reported CIs are reproducible

## What is not sandboxed today

The subprocess boundary blocks accidental cross-run state but does not
prevent an adversarial submission from:

- Making network requests (there is no egress filter)
- Reading files outside the temp directory
- Consuming excess memory or CPU beyond the timeout
- Emitting output to stdout

For research-quality evaluation this is acceptable because the
submissions are model outputs, not untrusted human code. For hostile
red-team use the natural upgrade path is:

1. Wrap the subprocess in a Docker image with a distroless Python base,
   no network, a read-only root filesystem, and a tmpfs work directory
2. Use gVisor or Firecracker for stronger kernel isolation
3. Apply `resource.setrlimit` for CPU and memory ceilings

The verifier code is deliberately factored so that step 1 is a
single-file change to `run_behavioral_comparison`: everything already
happens through a script file passed to a subprocess, so swapping the
executable for `docker run` is direct.

## Contamination argument

- Tasks were written by the author for this environment. They do not
  appear in HumanEval, MBPP, LeetCode, or public tutorial code.
- The refactor pairs (imperative to comprehension, recursion to
  iteration, and so on) are common in tutorials, but the specific
  functions, edge cases, and exception behaviors are novel here.
- The verifier compares against the reference function using a large
  input set that includes edge cases (empty inputs, single-element
  inputs, non-standard types, iterators). Memorized surface answers
  will not pass the behavioral check.

## Where to look in the code

- `src/behavior_rewrite_env/verifier.py`: the parse-scan-AST-behavior
  pipeline and the runner script generator
- `src/behavior_rewrite_env/tasks/`: one file per task with the
  original source, input specs, and structural constraints
- `src/behavior_rewrite_env/adversarial/cheats.py`: the seven cheat
  strategies used to prove the verifier is sound
