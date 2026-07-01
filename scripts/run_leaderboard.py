"""
Run the leaderboard.

By default only deterministic baselines run so the pipeline is exercised
without external API access. Pass --include-real to add adapters that
call OpenAI, Anthropic, or OpenRouter (each requires the matching
environment variable to be set).
"""

import argparse
import os
import sys
from pathlib import Path

from behavior_rewrite_env.environment import load_environment
from behavior_rewrite_env.leaderboard.adapters import (
    AnthropicAdapter,
    DETERMINISTIC_BASELINES,
    OpenAIAdapter,
    OpenRouterAdapter,
)
from behavior_rewrite_env.leaderboard.runner import (
    LeaderboardReport,
    format_table,
    per_task_breakdown,
    run_model_on_environment,
)


def _collect_adapters(include_real: bool):
    adapters = list(DETERMINISTIC_BASELINES)
    if include_real:
        if os.environ.get("OPENAI_API_KEY"):
            adapters.append(OpenAIAdapter())
        if os.environ.get("ANTHROPIC_API_KEY"):
            adapters.append(AnthropicAdapter())
        if os.environ.get("OPENROUTER_API_KEY"):
            adapters.append(OpenRouterAdapter())
    return adapters


def _combined_env_task_count() -> int:
    total = 0
    for split in ("train", "eval"):
        total += len(load_environment(split).tasks)
    return total


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="LEADERBOARD.md",
                        help="Output file for the leaderboard report.")
    parser.add_argument("--include-real", action="store_true",
                        help="Include real model adapters that require API keys.")
    args = parser.parse_args()

    adapters = _collect_adapters(include_real=args.include_real)
    print(f"Running {len(adapters)} adapters against combined train+eval splits...")

    combined_results = []
    for adapter in adapters:
        print(f"  {adapter.name}...")
        train_result = run_model_on_environment(adapter, split="train")
        eval_result = run_model_on_environment(adapter, split="eval")
        train_result.per_task.extend(eval_result.per_task)
        combined_results.append(train_result)

    n_tasks = _combined_env_task_count()
    report = LeaderboardReport(results=combined_results, num_tasks=n_tasks)

    body = []
    body.append("# Leaderboard")
    body.append("")
    body.append(f"Evaluated across all {n_tasks} tasks (train + eval splits).")
    body.append("Ranking is by the lower bound of the bootstrap 95% mean-score interval.")
    body.append("")
    body.append("## Aggregate scores")
    body.append("")
    body.append(format_table(report))
    body.append("")
    body.append("## Per-task breakdown")
    body.append("")
    body.append(per_task_breakdown(report))
    body.append("")

    output_path = Path(args.output)
    output_path.write_text("\n".join(body))
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
