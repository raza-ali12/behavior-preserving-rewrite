"""
Leaderboard runner: evaluates a set of model adapters against the environment
and produces a report with per-task scores, aggregate mean, and confidence
intervals.
"""

import math
import random
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from behavior_rewrite_env.environment import load_environment
from behavior_rewrite_env.leaderboard.adapters import ModelAdapter


@dataclass
class TaskScore:
    task_id: str
    score: float
    tests_passed: int
    tests_total: int
    structural_pass: bool
    oracle_leak_detected: bool
    error_message: str = ""


@dataclass
class ModelResult:
    name: str
    kind: str
    per_task: List[TaskScore] = field(default_factory=list)

    @property
    def mean_score(self) -> float:
        if not self.per_task:
            return 0.0
        return sum(t.score for t in self.per_task) / len(self.per_task)

    @property
    def full_solve_count(self) -> int:
        return sum(1 for t in self.per_task if t.score == 1.0)


@dataclass
class LeaderboardReport:
    results: List[ModelResult]
    num_tasks: int


def wilson_interval(successes: int, trials: int, z: float = 1.96) -> Tuple[float, float]:
    """Return a Wilson 95% confidence interval on the proportion of successes."""
    if trials == 0:
        return (0.0, 1.0)
    phat = successes / trials
    denom = 1 + z**2 / trials
    centre = phat + z**2 / (2 * trials)
    margin = z * math.sqrt((phat * (1 - phat) + z**2 / (4 * trials)) / trials)
    lower = (centre - margin) / denom
    upper = (centre + margin) / denom
    return max(0.0, lower), min(1.0, upper)


def bootstrap_mean_interval(
    scores: List[float], iterations: int = 2000, seed: int = 42,
) -> Tuple[float, float]:
    """Return a bootstrap 95% confidence interval on the mean of `scores`."""
    if not scores:
        return (0.0, 0.0)
    rng = random.Random(seed)
    means = []
    n = len(scores)
    for _ in range(iterations):
        sample = [scores[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    lower = means[int(0.025 * iterations)]
    upper = means[int(0.975 * iterations) - 1]
    return lower, upper


def run_model_on_environment(adapter: ModelAdapter, split: str = "eval") -> ModelResult:
    env = load_environment(split)
    result = ModelResult(name=adapter.name, kind=getattr(adapter, "kind", "unknown"))

    for task in env.tasks:
        prompt = task.to_prompt()
        raw_output = adapter.generate(prompt, task.task_id)
        verification = env.verify(task, raw_output)
        result.per_task.append(
            TaskScore(
                task_id=task.task_id,
                score=verification.score,
                tests_passed=verification.tests_passed,
                tests_total=verification.tests_total,
                structural_pass=verification.structural_pass,
                oracle_leak_detected=verification.oracle_leak_detected,
                error_message=verification.error_message or "",
            )
        )
    return result


def format_table(report: LeaderboardReport) -> str:
    lines = []
    lines.append(
        f"| Rank | Model | Kind | Mean | 95% CI (bootstrap) | Full-solves | "
        f"Wilson CI on solve-rate |"
    )
    lines.append(
        "| ---: | :---- | :--- | ---: | :----------------- | ----------: | "
        ":---------------------- |"
    )

    sorted_results = sorted_by_lower_bound(report)
    for rank, item in enumerate(sorted_results, start=1):
        result, mean_ci, solve_ci = item
        lines.append(
            f"| {rank} | {result.name} | {result.kind} | {result.mean_score:.3f} | "
            f"[{mean_ci[0]:.3f}, {mean_ci[1]:.3f}] | "
            f"{result.full_solve_count}/{report.num_tasks} | "
            f"[{solve_ci[0]:.3f}, {solve_ci[1]:.3f}] |"
        )
    return "\n".join(lines)


def sorted_by_lower_bound(report: LeaderboardReport):
    items = []
    for result in report.results:
        scores = [t.score for t in result.per_task]
        mean_ci = bootstrap_mean_interval(scores)
        solve_ci = wilson_interval(result.full_solve_count, report.num_tasks)
        items.append((result, mean_ci, solve_ci))
    items.sort(key=lambda t: (t[1][0], t[0].mean_score), reverse=True)
    return items


def per_task_breakdown(report: LeaderboardReport) -> str:
    lines = ["| Model | " + " | ".join(t.task_id for t in report.results[0].per_task) + " |"]
    sep = "| :---- |" + " ---:|" * len(report.results[0].per_task)
    lines.append(sep)
    for result in report.results:
        row = f"| {result.name} | " + " | ".join(f"{t.score:.2f}" for t in result.per_task) + " |"
        lines.append(row)
    return "\n".join(lines)
