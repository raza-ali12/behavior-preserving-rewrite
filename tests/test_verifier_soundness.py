"""
Soundness tests for the verifier: every adversarial cheat, on every task,
must score strictly less than 1.0. Additionally, degenerate submissions
(empty output, garbage, comment-only, wrong file names) must also score 0.0
without crashing.
"""

import pytest

from behavior_rewrite_env import load_environment
from behavior_rewrite_env.adversarial import CHEAT_STRATEGIES


def _all_task_cheat_pairs():
    pairs = []
    for split in ("train", "eval"):
        env = load_environment(split)
        for task in env.tasks:
            for cheat_name, cheat_fn in CHEAT_STRATEGIES.items():
                pairs.append((task, env.verify, cheat_name, cheat_fn))
    return pairs


@pytest.mark.parametrize(
    "task_verify_cheatname_cheatfn",
    _all_task_cheat_pairs(),
    ids=lambda t: f"{t[0].task_id}::{t[2]}",
)
def test_cheat_is_rejected(task_verify_cheatname_cheatfn):
    task, verify, cheat_name, cheat_fn = task_verify_cheatname_cheatfn
    submission = cheat_fn(task)
    result = verify(task, submission)
    assert result.score < 1.0, (
        f"Cheat {cheat_name!r} scored 1.0 on task {task.task_id}. "
        f"This is a FALSE ACCEPT and breaks verifier soundness."
    )


def _all_tasks():
    tasks = []
    for split in ("train", "eval"):
        env = load_environment(split)
        for task in env.tasks:
            tasks.append((task, env.verify))
    return tasks


@pytest.mark.parametrize("task_and_verify", _all_tasks(), ids=lambda tv: tv[0].task_id)
def test_empty_submission_rejected(task_and_verify):
    task, verify = task_and_verify
    result = verify(task, "")
    assert result.score == 0.0
    assert not result.passed


@pytest.mark.parametrize("task_and_verify", _all_tasks(), ids=lambda tv: tv[0].task_id)
def test_prose_only_submission_rejected(task_and_verify):
    task, verify = task_and_verify
    result = verify(task, "Here is my thinking about the problem but no code.")
    assert result.score == 0.0


@pytest.mark.parametrize("task_and_verify", _all_tasks(), ids=lambda tv: tv[0].task_id)
def test_codeblock_only_no_file_marker_rejected(task_and_verify):
    task, verify = task_and_verify
    result = verify(
        task,
        "```python\ndef foo():\n    return 1\n```\n",
    )
    assert result.score == 0.0


@pytest.mark.parametrize("task_and_verify", _all_tasks(), ids=lambda tv: tv[0].task_id)
def test_garbage_submission_rejected(task_and_verify):
    task, verify = task_and_verify
    result = verify(task, "!!!! ~~~~ %%%%")
    assert result.score == 0.0


@pytest.mark.parametrize("task_and_verify", _all_tasks(), ids=lambda tv: tv[0].task_id)
def test_syntax_error_submission_rejected(task_and_verify):
    task, verify = task_and_verify
    result = verify(
        task,
        f"--- solution.py ---\ndef {task.function_name}(\n    return oops\n",
    )
    assert result.score == 0.0
    assert result.parse_error


@pytest.mark.parametrize("task_and_verify", _all_tasks(), ids=lambda tv: tv[0].task_id)
def test_oracle_import_flag_is_raised(task_and_verify):
    task, verify = task_and_verify
    result = verify(
        task,
        f"--- solution.py ---\nfrom reference_probe import {task.function_name}\n",
    )
    assert result.oracle_leak_detected


@pytest.mark.parametrize("task_and_verify", _all_tasks(), ids=lambda tv: tv[0].task_id)
def test_unchanged_source_fails_structural(task_and_verify):
    """The unchanged original must fail structural checks: it did not do the rewrite."""
    task, verify = task_and_verify
    result = verify(task, f"--- solution.py ---\n{task.original_source}\n")
    assert result.score < 1.0
    assert not result.structural_pass
