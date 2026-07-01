"""
Task 007: Convert a functools.reduce call into an explicit imperative loop
while preserving the exact seed and short-circuit exception behavior.

Difficulty: Medium
Rewrite type: functools.reduce -> explicit for loop
"""

from behavior_rewrite_env.types import TaskInstance


def create_task() -> TaskInstance:
    original_source = '''
from functools import reduce


def weighted_sum(pairs, initial):
    """Compute sum(weight * value for weight, value in pairs) starting from `initial`.

    Non-numeric weight or value raises TypeError.
    Empty pairs returns `initial` unchanged.
    None initial raises TypeError on first multiplication.
    """
    return reduce(lambda acc, wv: acc + wv[0] * wv[1], pairs, initial)
'''.strip()

    reference_probe = original_source

    input_specs = [
        '([(2, 3), (1, 4)], 0)',
        '([], 100)',
        '([(1, 1)], 0)',
        '([(0, 10), (0, 20)], 5)',
        '([(1, 1), (2, 2), (3, 3)], 0)',
        '([(1.5, 2.0)], 1.0)',
        '([(2, 3)], -100)',
        '([(1, 1)] * 100, 0)',
        '([(10, 10)], 0)',
        '([("bad", 2)], 0)',
        '([(2, "bad")], 0)',
        '([(1, 2)], None)',
        '([(1, 2)], "text")',
        '([], None)',
        '([(1, 1), (2, 2)], 1000000)',
    ]

    return TaskInstance(
        task_id="task_007_reduce_to_loop",
        instruction=(
            "Rewrite the function `weighted_sum` to use an explicit for-loop "
            "and accumulator variable instead of `functools.reduce`. The "
            "rewritten version must produce identical output on every "
            "input, including raising the same exception types on invalid "
            "inputs. Do not import or call `reduce` inside the function "
            "body."
        ),
        original_source=original_source,
        function_name="weighted_sum",
        input_specs=input_specs,
        reference_probe=reference_probe,
        required_ast_nodes=["For"],
        forbidden_ast_nodes=[],
        forbidden_function_calls=["reduce"],
        forbidden_substrings=[],
        difficulty="medium",
    )
