"""Core data types for the environment."""

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional


@dataclass
class TaskInstance:
    task_id: str
    instruction: str
    original_source: str
    function_name: str
    input_specs: List[str]
    reference_probe: str
    required_ast_nodes: List[str] = field(default_factory=list)
    forbidden_ast_nodes: List[str] = field(default_factory=list)
    required_function_calls: List[str] = field(default_factory=list)
    forbidden_function_calls: List[str] = field(default_factory=list)
    forbidden_substrings: List[str] = field(default_factory=list)
    difficulty: str = "medium"
    timeout_seconds: int = 30

    def to_prompt(self) -> str:
        return (
            f"{self.instruction}\n\n"
            f"## Original function\n\n"
            f"```python\n{self.original_source}\n```\n\n"
            f"## Requirements\n\n"
            f"1. The rewritten function must have the same name: `{self.function_name}`\n"
            f"2. It must produce identical output to the original on every input in the test suite\n"
            f"3. It must preserve exception behavior: the same input that raises in the original "
            f"must raise the same exception type in your version\n"
            f"4. It must satisfy the structural constraints stated in the instruction\n\n"
            f"Respond with the full rewritten module as:\n\n"
            f"--- solution.py ---\n"
            f"<your rewritten code here>\n"
        )
