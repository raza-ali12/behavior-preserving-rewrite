"""
Task 003: Convert a manual counter loop into enumerate() while preserving
behavior on generators and preserving the exact index values emitted.

Difficulty: Easy-Medium
Rewrite type: manual counter -> enumerate
"""

from behavior_rewrite_env.types import TaskInstance


def create_task() -> TaskInstance:
    original_source = '''
def index_labeled(items, start):
    """Return a list of (index, item) tuples starting from `start`.

    Empty input returns empty list.
    Preserves the exact index values so callers can rely on integer offsets.
    """
    result = []
    i = start
    for item in items:
        result.append((i, item))
        i = i + 1
    return result
'''.strip()

    reference_probe = original_source

    input_specs = [
        '(["a", "b", "c"], 0)',
        '([], 0)',
        '(["only"], 5)',
        '(["x", "y"], -3)',
        '(["a"] * 10, 100)',
        '(("tuple", "form"), 0)',
        '(iter(["gen", "erator"]), 7)',
        '(["with", "negative", "start"], -100)',
        '(range(3), 0)',
        '("string_as_iter", 0)',
        '([], -5)',
        '(["mixed", 42, None], 1)',
        '(["hello"], 2**31)',
        '(None, 0)',
        '({"dict_keys": 1, "iter": 2}, 0)',
    ]

    return TaskInstance(
        task_id="task_003_enumerate",
        instruction=(
            "Rewrite the function `index_labeled` to use Python's built-in "
            "`enumerate` for producing the index. The rewritten version must "
            "produce identical output on every input, including raising the "
            "same exceptions on invalid inputs. Do not use `+ 1`, `+= 1`, "
            "or any manual counter variable inside the function body."
        ),
        original_source=original_source,
        function_name="index_labeled",
        input_specs=input_specs,
        reference_probe=reference_probe,
        required_ast_nodes=[],
        forbidden_ast_nodes=["AugAssign"],
        forbidden_function_calls=[],
        forbidden_substrings=["+ 1", "+1"],
        difficulty="easy-medium",
    )
