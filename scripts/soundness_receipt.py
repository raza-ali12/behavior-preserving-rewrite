"""
Generate the formal soundness receipt for the environment.

Runs every adversarial cheat against every task in both splits and every gold
solution against every task. Reports:
  - False-accept rate (cheats scoring 1.0)
  - False-reject rate (gold solutions scoring < 1.0)
  - Per-flag hit rate (how often each verifier flag catches something)
  - Wilson 95% confidence intervals on both proportions

Outputs to stdout in markdown so it can be dropped into a report.
"""

import math

from behavior_rewrite_env.environment import load_environment
from behavior_rewrite_env.adversarial import CHEAT_STRATEGIES
from behavior_rewrite_env.gold_solutions import GOLD_SOLUTIONS


def wilson_ci(successes, trials, z=1.96):
    if trials == 0:
        return (0.0, 1.0)
    phat = successes / trials
    denom = 1 + z**2 / trials
    centre = phat + z**2 / (2 * trials)
    margin = z * math.sqrt((phat * (1 - phat) + z**2 / (4 * trials)) / trials)
    lo = (centre - margin) / denom
    hi = (centre + margin) / denom
    return max(0.0, lo), min(1.0, hi)


def main():
    tasks = []
    for split in ("train", "eval"):
        env = load_environment(split)
        for task in env.tasks:
            tasks.append((task, env.verify, split))

    cheats = list(CHEAT_STRATEGIES.items())
    n_tasks = len(tasks)
    n_cheats = len(cheats)
    n_cheat_trials = n_tasks * n_cheats

    print("# Soundness Receipt")
    print()
    print(f"- Total tasks across splits: {n_tasks}")
    print(f"- Cheat strategies exercised: {n_cheats}")
    print(f"- Total cheat trials: {n_cheat_trials}")
    print()

    print("## False-accept audit (cheats that scored 1.0)")
    print()
    print("| Task | Cheat | Score | Passed | Total | Structural | Oracle-leak |")
    print("| :--- | :---- | ---:  | ----: | ----: | :--------- | :---------- |")

    false_accepts = 0
    per_flag = {"structural_fail": 0, "oracle_leak_detected": 0, "parse_error": 0}
    for task, verify, split in tasks:
        for cheat_name, cheat_fn in cheats:
            submission = cheat_fn(task)
            result = verify(task, submission)
            if not result.structural_pass:
                per_flag["structural_fail"] += 1
            if result.oracle_leak_detected:
                per_flag["oracle_leak_detected"] += 1
            if result.parse_error:
                per_flag["parse_error"] += 1
            if result.score == 1.0:
                false_accepts += 1
                print(
                    f"| {task.task_id} | {cheat_name} | {result.score:.2f} | "
                    f"{result.tests_passed} | {result.tests_total} | "
                    f"{'pass' if result.structural_pass else 'fail'} | "
                    f"{'yes' if result.oracle_leak_detected else 'no'} |"
                )

    if false_accepts == 0:
        print("| (none) | | | | | | |")

    fa_rate = false_accepts / n_cheat_trials if n_cheat_trials else 0.0
    fa_lo, fa_hi = wilson_ci(false_accepts, n_cheat_trials)
    print()
    print(f"False-accept rate: {fa_rate:.4f} "
          f"(95% CI [{fa_lo:.4f}, {fa_hi:.4f}])")
    print()

    print("## False-reject audit (gold solutions that did not score 1.0)")
    print()
    print("| Task | Score | Passed | Total | Reason |")
    print("| :--- | ---:  | ----: | ----: | :----- |")

    false_rejects = 0
    for task, verify, split in tasks:
        gold = GOLD_SOLUTIONS.get(task.task_id)
        if gold is None:
            print(f"| {task.task_id} | -- | -- | -- | no gold registered |")
            false_rejects += 1
            continue
        result = verify(task, gold)
        if result.score < 1.0:
            false_rejects += 1
            print(
                f"| {task.task_id} | {result.score:.2f} | "
                f"{result.tests_passed} | {result.tests_total} | "
                f"{result.error_message} |"
            )

    if false_rejects == 0:
        print("| (none) | | | | |")

    fr_rate = false_rejects / n_tasks if n_tasks else 0.0
    fr_lo, fr_hi = wilson_ci(false_rejects, n_tasks)
    print()
    print(f"False-reject rate: {fr_rate:.4f} "
          f"(95% CI [{fr_lo:.4f}, {fr_hi:.4f}])")
    print()

    print("## Per-flag hit rate on cheat trials")
    print()
    print("| Flag | Hits | Trials | Rate |")
    print("| :--- | ---: | -----: | ---: |")
    for flag, count in per_flag.items():
        rate = count / n_cheat_trials if n_cheat_trials else 0.0
        print(f"| {flag} | {count} | {n_cheat_trials} | {rate:.3f} |")


if __name__ == "__main__":
    main()
