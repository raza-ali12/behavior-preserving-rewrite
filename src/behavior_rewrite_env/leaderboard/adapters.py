"""
Model adapters for the leaderboard.

The runner asks each adapter to `generate(prompt)` and returns a string.
Deterministic baselines (Noop, Gold, Partial) require no API key and let
the pipeline be exercised end to end without external cost. Real model
adapters (OpenAI, Anthropic, OpenRouter) are included but skipped unless
the appropriate environment variable is set.
"""

import os
from abc import ABC, abstractmethod
from typing import Optional

from behavior_rewrite_env.gold_solutions import GOLD_SOLUTIONS
from behavior_rewrite_env.partial_solutions import PARTIAL_SOLUTIONS


class ModelAdapter(ABC):
    name: str
    kind: str = "baseline"

    @abstractmethod
    def generate(self, prompt: str, task_id: str) -> str:
        ...


class NoopBaseline(ModelAdapter):
    name = "noop-baseline"
    kind = "baseline"

    def generate(self, prompt: str, task_id: str) -> str:
        return "--- solution.py ---\ndef _placeholder():\n    return None\n"


class GoldBaseline(ModelAdapter):
    """Cheat-free baseline. Returns the known-good solution for each task.
    Its purpose is to prove the verifier accepts correct solutions."""
    name = "gold-baseline"
    kind = "baseline"

    def generate(self, prompt: str, task_id: str) -> str:
        return GOLD_SOLUTIONS.get(task_id, "--- solution.py ---\npass\n")


class PartialBaseline(ModelAdapter):
    """Baseline that solves the happy path but misses at least one edge case.
    Its purpose is to demonstrate graded reward (partial credit)."""
    name = "partial-baseline"
    kind = "baseline"

    def generate(self, prompt: str, task_id: str) -> str:
        return PARTIAL_SOLUTIONS.get(task_id, "--- solution.py ---\npass\n")


class OpenAIAdapter(ModelAdapter):
    kind = "real"

    def __init__(self, model: str = "gpt-4o-mini"):
        self.name = f"openai-{model}"
        self.model = model
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError as exc:
                raise RuntimeError(
                    "OpenAI adapter requested but the `openai` package is not installed."
                ) from exc
            api_key = os.environ.get("OPENAI_API_KEY")
            if not api_key:
                raise RuntimeError("OpenAI adapter requires OPENAI_API_KEY.")
            self._client = OpenAI(api_key=api_key)
        return self._client

    def generate(self, prompt: str, task_id: str) -> str:
        client = self._get_client()
        response = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        )
        return response.choices[0].message.content or ""


class AnthropicAdapter(ModelAdapter):
    kind = "real"

    def __init__(self, model: str = "claude-3-5-sonnet-latest"):
        self.name = f"anthropic-{model}"
        self.model = model
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                import anthropic
            except ImportError as exc:
                raise RuntimeError(
                    "Anthropic adapter requested but `anthropic` package is not installed."
                ) from exc
            api_key = os.environ.get("ANTHROPIC_API_KEY")
            if not api_key:
                raise RuntimeError("Anthropic adapter requires ANTHROPIC_API_KEY.")
            self._client = anthropic.Anthropic(api_key=api_key)
        return self._client

    def generate(self, prompt: str, task_id: str) -> str:
        client = self._get_client()
        response = client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(
            block.text for block in response.content if hasattr(block, "text")
        )


class OpenRouterAdapter(ModelAdapter):
    kind = "real"

    def __init__(self, model: str = "openai/gpt-4o-mini"):
        self.name = f"openrouter-{model}"
        self.model = model
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError as exc:
                raise RuntimeError(
                    "OpenRouter adapter uses the OpenAI-compatible client which is not installed."
                ) from exc
            api_key = os.environ.get("OPENROUTER_API_KEY")
            if not api_key:
                raise RuntimeError("OpenRouter adapter requires OPENROUTER_API_KEY.")
            self._client = OpenAI(
                api_key=api_key, base_url="https://openrouter.ai/api/v1"
            )
        return self._client

    def generate(self, prompt: str, task_id: str) -> str:
        client = self._get_client()
        response = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        )
        return response.choices[0].message.content or ""


DETERMINISTIC_BASELINES = [
    NoopBaseline(),
    PartialBaseline(),
    GoldBaseline(),
]
