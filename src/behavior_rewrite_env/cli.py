"""Command-line interface for running and evaluating tasks."""

import argparse
import json
import sys
from pathlib import Path

from behavior_rewrite_env.environment import load_environment
from behavior_rewrite_env.gold_solutions import GOLD_SOLUTIONS


def cmd_list(args):
    env = load_environment(args.split)
    for task in env.tasks:
        print(f"{task.task_id}\t{task.difficulty}\t{task.function_name}")


def cmd_show(args):
    env = load_environment(args.split)
    for task in env.tasks:
        if task.task_id == args.task_id:
            print("--- instruction ---")
            print(task.instruction)
            print("\n--- original ---")
            print(task.original_source)
            print("\n--- structural constraints ---")
            print(f"required_ast_nodes = {task.required_ast_nodes}")
            print(f"forbidden_ast_nodes = {task.forbidden_ast_nodes}")
            print(f"required_function_calls = {task.required_function_calls}")
            print(f"forbidden_function_calls = {task.forbidden_function_calls}")
            print(f"forbidden_substrings = {task.forbidden_substrings}")
            print(f"\ntest inputs: {len(task.test_inputs)} cases")
            return
    print(f"Task {args.task_id} not found.", file=sys.stderr)
    sys.exit(1)


def cmd_evaluate(args):
    env = load_environment(args.split)
    task = next((t for t in env.tasks if t.task_id == args.task_id), None)
    if task is None:
        print(f"Task {args.task_id} not found.", file=sys.stderr)
        sys.exit(1)

    submission = Path(args.submission).read_text()
    result = env.verify(task, submission)
    output = {
        "task_id": task.task_id,
        "score": result.score,
        "tests_passed": result.tests_passed,
        "tests_total": result.tests_total,
        "structural_pass": result.structural_pass,
        "oracle_leak_detected": result.oracle_leak_detected,
        "parse_error": result.parse_error,
        "missing_required_nodes": result.missing_required_nodes,
        "found_forbidden_nodes": result.found_forbidden_nodes,
        "error_message": result.error_message,
    }
    print(json.dumps(output, indent=2))


def cmd_evaluate_gold(args):
    env = load_environment(args.split)
    all_pass = True
    for task in env.tasks:
        gold = GOLD_SOLUTIONS.get(task.task_id)
        if gold is None:
            print(f"{task.task_id}: no gold solution registered")
            all_pass = False
            continue
        result = env.verify(task, gold)
        status = "PASS" if result.passed else "FAIL"
        print(f"{task.task_id}: {status} (score {result.score:.3f}, "
              f"{result.tests_passed}/{result.tests_total})")
        if not result.passed:
            print(f"  reason: {result.error_message}")
            all_pass = False
    sys.exit(0 if all_pass else 1)


def main():
    parser = argparse.ArgumentParser(prog="bpr-eval")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_list = subparsers.add_parser("list", help="List tasks in a split.")
    p_list.add_argument("--split", default="eval", choices=["train", "eval"])
    p_list.set_defaults(func=cmd_list)

    p_show = subparsers.add_parser("show", help="Show a task's details.")
    p_show.add_argument("task_id")
    p_show.add_argument("--split", default="eval", choices=["train", "eval"])
    p_show.set_defaults(func=cmd_show)

    p_eval = subparsers.add_parser("evaluate", help="Evaluate a submission.")
    p_eval.add_argument("task_id")
    p_eval.add_argument("submission")
    p_eval.add_argument("--split", default="eval", choices=["train", "eval"])
    p_eval.set_defaults(func=cmd_evaluate)

    p_gold = subparsers.add_parser("evaluate-gold", help="Verify all gold solutions score 1.0.")
    p_gold.add_argument("--split", default="eval", choices=["train", "eval"])
    p_gold.set_defaults(func=cmd_evaluate_gold)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
