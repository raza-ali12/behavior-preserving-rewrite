"""
Task 008: Convert nested for-loops into itertools.product while preserving
iteration order and behavior on empty iterables.

Difficulty: Medium-Hard
Rewrite type: nested for loops -> itertools.product
"""

from behavior_rewrite_env.types import TaskInstance


def create_task() -> TaskInstance:
    original_source = '''
def cartesian_labels(rows, cols, prefix):
    """Produce labels like f"{prefix}{row}_{col}" for every row-col pair.

    Empty rows or cols yields empty list.
    Non-iterable rows or cols raises TypeError.
    Iteration order: outer loop is rows, inner loop is cols.
    """
    result = []
    for r in rows:
        for c in cols:
            result.append(f"{prefix}{r}_{c}")
    return result
'''.strip()

    reference_probe = original_source

    input_specs = [
        '(["a", "b"], [1, 2], "x_")',
        '([], [1, 2], "x_")',
        '(["a"], [], "x_")',
        '([], [], "x_")',
        '(["only"], ["single"], "")',
        '(["a", "b", "c"], [1, 2, 3], "p_")',
        '(range(3), range(3), "n_")',
        '(["r1", "r2"], ["c1", "c2"], "AB_")',
        '(["a"], [1], "prefix_")',
        '(["a", "b"], [1, 2, 3, 4], "")',
        '(("tuple", "rows"), (10, 20), "T_")',
        '(None, [1, 2], "x_")',
        '(["a"], None, "x_")',
        '(["a", "b"], [1, 2], None)',
    ]

    return TaskInstance(
        task_id="task_008_itertools_product",
        instruction=(
            "Rewrite the function `cartesian_labels` to use "
            "`itertools.product` instead of the nested for-loops. The "
            "rewritten version must produce identical output on every "
            "input, including raising the same exception types on invalid "
            "inputs and preserving the same row-outer col-inner iteration "
            "order. Do not use any nested for-loops inside the function "
            "body. Exactly one for-loop or list comprehension is allowed."
        ),
        original_source=original_source,
        function_name="cartesian_labels",
        input_specs=input_specs,
        reference_probe=reference_probe,
        required_ast_nodes=[],
        forbidden_ast_nodes=["NestedFor"],
        required_function_calls=["product"],
        forbidden_function_calls=[],
        forbidden_substrings=[],
        difficulty="medium-hard",
    )
