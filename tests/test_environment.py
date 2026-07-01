"""Tests for environment loading and task structural integrity."""

import pytest

from behavior_rewrite_env import load_environment
from behavior_rewrite_env.types import TaskInstance


def test_load_environment_train():
    env = load_environment("train")
    assert env.name == "behavior-preserving-rewrite"
    assert len(env.tasks) > 0
    assert callable(env.verify)


def test_load_environment_eval():
    env = load_environment("eval")
    assert env.name == "behavior-preserving-rewrite"
    assert len(env.tasks) > 0


def test_all_tasks_have_test_inputs():
    for split in ("train", "eval"):
        env = load_environment(split)
        for task in env.tasks:
            assert isinstance(task, TaskInstance)
            assert len(task.input_specs) >= 10, (
                f"{task.task_id} has fewer than 10 input specs; "
                f"soundness requires broad behavioral coverage"
            )


def test_all_tasks_have_original_source():
    for split in ("train", "eval"):
        env = load_environment(split)
        for task in env.tasks:
            assert task.original_source.strip(), f"{task.task_id} missing original_source"
            assert task.function_name in task.original_source, (
                f"{task.task_id}: function_name {task.function_name!r} not present in source"
            )


def test_all_tasks_have_reference_probe():
    for split in ("train", "eval"):
        env = load_environment(split)
        for task in env.tasks:
            assert task.reference_probe.strip(), f"{task.task_id} missing reference_probe"


def test_task_ids_unique():
    seen = set()
    for split in ("train", "eval"):
        env = load_environment(split)
        for task in env.tasks:
            assert task.task_id not in seen, f"duplicate task_id: {task.task_id}"
            seen.add(task.task_id)


def test_task_prompt_contains_key_pieces():
    env = load_environment("train")
    task = env.tasks[0]
    prompt = task.to_prompt()
    assert task.instruction in prompt
    assert task.original_source in prompt
    assert task.function_name in prompt
