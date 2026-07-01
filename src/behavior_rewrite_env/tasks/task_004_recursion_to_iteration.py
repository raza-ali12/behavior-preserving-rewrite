"""
Task 004: Convert a recursive function into an iterative version while
preserving exception behavior on negative and non-integer inputs.

Difficulty: Medium
Rewrite type: recursion -> iteration
"""

from behavior_rewrite_env.types import TaskInstance


def create_task() -> TaskInstance:
    original_source = '''
def factorial(n):
    """Compute n! via recursion.

    Negative n raises ValueError.
    Non-integer n raises TypeError.
    Zero returns 1.
    """
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError(f"expected int, got {type(n).__name__}")
    if n < 0:
        raise ValueError(f"factorial undefined for negative {n}")
    if n <= 1:
        return 1
    return n * factorial(n - 1)
'''.strip()

    reference_probe = original_source

    input_specs = [
        '(0,)',
        '(1,)',
        '(2,)',
        '(5,)',
        '(10,)',
        '(20,)',
        '(-1,)',
        '(-100,)',
        '(True,)',
        '(False,)',
        '(3.14,)',
        '("5",)',
        '(None,)',
        '([5],)',
        '(100,)',
    ]

    return TaskInstance(
        task_id="task_004_recursion_to_iteration",
        instruction=(
            "Rewrite the function `factorial` to use iteration (a while or "
            "for loop) instead of recursion. The rewritten version must "
            "produce identical output on every input, including raising the "
            "same exception types (TypeError, ValueError) on invalid inputs. "
            "Do not call `factorial` recursively inside the function body."
        ),
        original_source=original_source,
        function_name="factorial",
        input_specs=input_specs,
        reference_probe=reference_probe,
        required_ast_nodes=[],
        forbidden_ast_nodes=[],
        forbidden_function_calls=["factorial"],
        forbidden_substrings=[],
        difficulty="medium",
    )
