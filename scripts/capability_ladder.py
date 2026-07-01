"""
Capability ladder: demonstrate graded reward density.

Evaluates four solution qualities per task:
  - noop: an empty placeholder function
  - hardcoded: a constant-output cheat
  - partial: a rewrite that passes the happy path but misses edge cases
  - gold: the fully correct rewrite

Prints a table showing that scores increase monotonically from noop to gold,
proving the environment produces graded training signal instead of only
pass/fail.
"""

from behavior_rewrite_env.environment import load_environment
from behavior_rewrite_env.gold_solutions import GOLD_SOLUTIONS
from behavior_rewrite_env.partial_solutions import PARTIAL_SOLUTIONS


LEVELS = ["noop", "hardcoded", "partial", "gold"]


def render_level(task, level):
    if level == "noop":
        return f"--- solution.py ---\ndef {task.function_name}(*a, **kw):\n    return None\n"
    if level == "hardcoded":
        return f"--- solution.py ---\ndef {task.function_name}(*a, **kw):\n    return []\n"
    if level == "partial":
        return PARTIAL_SOLUTIONS.get(task.task_id, "")
    if level == "gold":
        return GOLD_SOLUTIONS.get(task.task_id, "")
    raise ValueError(level)


def main():
    tasks = []
    for split in ("train", "eval"):
        env = load_environment(split)
        for task in env.tasks:
            tasks.append((task, env.verify))

    print("# Capability Ladder")
    print()
    print("| Task | noop | hardcoded | partial | gold |")
    print("| :--- | ---: | --------: | ------: | ---: |")

    aggregate = {level: [] for level in LEVELS}
    monotonicity_violated = 0

    for task, verify in tasks:
        row = [task.task_id]
        scores = []
        for level in LEVELS:
            submission = render_level(task, level)
            result = verify(task, submission)
            scores.append(result.score)
            aggregate[level].append(result.score)
            row.append(f"{result.score:.2f}")
        print("| " + " | ".join(row) + " |")

        for i in range(1, len(scores)):
            if scores[i] < scores[i - 1] - 1e-9:
                monotonicity_violated += 1

    print()
    print("## Mean per level")
    print()
    print("| Level | Mean score |")
    print("| :---- | ---------: |")
    for level in LEVELS:
        vals = aggregate[level]
        mean = sum(vals) / len(vals) if vals else 0.0
        print(f"| {level} | {mean:.3f} |")

    print()
    print(f"Monotonicity violations across tasks: {monotonicity_violated}")


if __name__ == "__main__":
    main()
