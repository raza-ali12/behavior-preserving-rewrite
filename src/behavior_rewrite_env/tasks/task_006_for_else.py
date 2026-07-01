"""
Task 006: Convert a for-else pattern into an explicit found flag.

Difficulty: Medium
Rewrite type: for-else -> explicit flag
"""

from behavior_rewrite_env.types import TaskInstance


def create_task() -> TaskInstance:
    original_source = '''
def find_first_matching(items, predicate):
    """Return the first item that matches predicate, or a sentinel if none do.

    Uses Python's for-else pattern where else runs only if the loop
    completed without break.

    Empty input returns ("not_found", None).
    Predicate raising an exception propagates.
    Match returns ("found", item).
    """
    for item in items:
        if predicate(item):
            return ("found", item)
    else:
        return ("not_found", None)
'''.strip()

    reference_probe = original_source

    input_specs = [
        '([1, 2, 3, 4], lambda x: x > 2)',
        '([1, 2, 3], lambda x: x > 10)',
        '([], lambda x: True)',
        '([5], lambda x: x == 5)',
        '([5], lambda x: x != 5)',
        '(["a", "b", "c"], lambda x: x == "b")',
        '(list(range(100)), lambda x: x == 42)',
        '(list(range(100)), lambda x: x == 500)',
        '([None, 1, 2], lambda x: x is None)',
        '([True, False], lambda x: x is False)',
        '((1, 2, 3), lambda x: x == 3)',
        '(iter([1, 2, 3]), lambda x: x == 2)',
    ]

    return TaskInstance(
        task_id="task_006_for_else",
        instruction=(
            "Rewrite the function `find_first_matching` to remove the "
            "for-else pattern. Use an explicit boolean flag or an early "
            "return with a fallthrough return statement instead. The "
            "rewritten version must produce identical output on every "
            "input. Do not use the `for-else` construct anywhere in the "
            "function body."
        ),
        original_source=original_source,
        function_name="find_first_matching",
        input_specs=input_specs,
        reference_probe=reference_probe,
        required_ast_nodes=[],
        forbidden_ast_nodes=["ForElse", "WhileElse"],
        forbidden_function_calls=[],
        forbidden_substrings=[],
        difficulty="medium",
    )
