"""Verify that every gold solution scores 1.0 (zero false-reject)."""

import pytest

from behavior_rewrite_env import load_environment
from behavior_rewrite_env.gold_solutions import GOLD_SOLUTIONS


def _all_tasks():
    tasks = []
    for split in ("train", "eval"):
        env = load_environment(split)
        for task in env.tasks:
            tasks.append((task, env.verify))
    return tasks


@pytest.mark.parametrize("task_and_verify", _all_tasks(), ids=lambda tv: tv[0].task_id)
def test_gold_solution_scores_perfect(task_and_verify):
    task, verify = task_and_verify
    gold = GOLD_SOLUTIONS.get(task.task_id)
    assert gold is not None, f"No gold solution for {task.task_id}"

    result = verify(task, gold)
    assert result.score == 1.0, (
        f"Gold solution for {task.task_id} did not score 1.0. "
        f"score={result.score}, passed={result.tests_passed}/{result.tests_total}, "
        f"structural_pass={result.structural_pass}, error={result.error_message}"
    )
    assert result.structural_pass, (
        f"Gold solution for {task.task_id} failed structural check: "
        f"missing={result.missing_required_nodes}, forbidden={result.found_forbidden_nodes}"
    )
    assert not result.oracle_leak_detected
    assert not result.parse_error
    assert result.tests_passed == result.tests_total
