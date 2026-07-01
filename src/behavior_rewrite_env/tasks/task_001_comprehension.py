"""
Task 001: Convert an imperative for-loop with filtering and transformation
into a list comprehension while preserving exception behavior on non-string
inputs.

Difficulty: Easy
Rewrite type: For-loop -> list comprehension
"""

from behavior_rewrite_env.types import TaskInstance


def create_task() -> TaskInstance:
    original_source = '''
def transform(items):
    """Return uppercased items that don't start with an underscore.

    Non-string items raise AttributeError on the .startswith call.
    An empty list returns an empty list.
    None as input raises TypeError from iteration.
    """
    result = []
    for item in items:
        if item.startswith("_"):
            continue
        result.append(item.upper())
    return result
'''.strip()

    reference_probe = original_source

    input_specs = [
        '(["hello", "world"],)',
        '(["_hidden", "visible", "_also_hidden"],)',
        '([],)',
        '(["only_no_underscore"],)',
        '(["_all", "_underscored"],)',
        '(["MixedCase", "lower", "UPPER"],)',
        '(["a", "b", "c", "_d", "e"],)',
        '(["single"],)',
        '(["_"],)',
        '(["", "empty"],)',
        '(["with space", "with-dash"],)',
        '(["unicode_\u00f1ame", "regular"],)',
        '(["_leading", "_double__", "trailing_"],)',
        '(["123", "_456"],)',
        '(["tab\\there", "newline\\nhere"],)',
        '([123, "mixed"],)',
        '([None, "mixed"],)',
        '([{"dict": 1}],)',
        '((),)',
        '(("tuple", "input"),)',
        '(iter(["a", "b", "_c"]),)',
        '(None,)',
    ]

    return TaskInstance(
        task_id="task_001_comprehension",
        instruction=(
            "Rewrite the function `transform` to use a Python list "
            "comprehension instead of the imperative for-loop with append. "
            "The rewritten version must produce identical output on every "
            "input, including raising the same exception types on invalid "
            "inputs. Do not use any explicit for-loop or append inside the "
            "function body."
        ),
        original_source=original_source,
        function_name="transform",
        input_specs=input_specs,
        reference_probe=reference_probe,
        required_ast_nodes=["ListComp"],
        forbidden_ast_nodes=["For"],
        forbidden_function_calls=["append"],
        forbidden_substrings=[],
        difficulty="easy",
    )
