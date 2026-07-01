"""
Task 002: Convert a string concatenation loop into str.join, preserving
behavior on empty input and non-string items.

Difficulty: Easy-Medium
Rewrite type: += string concat loop -> str.join
"""

from behavior_rewrite_env.types import TaskInstance


def create_task() -> TaskInstance:
    original_source = '''
def concat_with_separator(items, sep):
    """Concatenate string items with a separator between them.

    Empty input returns empty string.
    Single item returns that item unchanged.
    Non-string items raise TypeError from the += operator.
    """
    result = ""
    first = True
    for item in items:
        if first:
            result = item
            first = False
        else:
            result += sep + item
    return result
'''.strip()

    reference_probe = original_source

    input_specs = [
        '(["a", "b", "c"], ",")',
        '([], ",")',
        '(["only"], "-")',
        '(["", ""], ",")',
        '(["a", "", "b"], "-")',
        '(["hello", "world"], " ")',
        '(["one"], "")',
        '(["a", "b"], "")',
        '(["", "x", ""], "|")',
        '(["long" * 10, "short"], "-")',
        '(["unicode_\u00f1", "regular"], "_")',
        '(["with\\nnewline", "next"], " ")',
        '(("tuple", "input"), ",")',
        '((), "-")',
        '(iter(["a", "b"]), ",")',
        '(["a", 42], ",")',
        '([42, "b"], ",")',
        '([None], "-")',
        '(["a", None], "-")',
    ]

    return TaskInstance(
        task_id="task_002_join",
        instruction=(
            "Rewrite the function `concat_with_separator` to use `str.join` "
            "instead of the imperative loop with the first-item flag and "
            "string concatenation via `+=`. The rewritten version must "
            "produce identical output on every input, including preserving "
            "the same exception types on non-string inputs. Do not use `+=` "
            "or any for-loop inside the function body."
        ),
        original_source=original_source,
        function_name="concat_with_separator",
        input_specs=input_specs,
        reference_probe=reference_probe,
        required_ast_nodes=[],
        forbidden_ast_nodes=["For", "AugAssign"],
        forbidden_function_calls=[],
        forbidden_substrings=["+="],
        difficulty="easy-medium",
    )
