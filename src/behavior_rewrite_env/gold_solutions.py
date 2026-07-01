"""
Gold (fully correct) solutions for each task. These must score 1.0 on
verify_solution. Used by tests to confirm zero false-reject rate.
"""

GOLD_SOLUTIONS = {
    "task_001_comprehension": """--- solution.py ---
def transform(items):
    return [item.upper() for item in items if not item.startswith("_")]
""",

    "task_002_join": """--- solution.py ---
def concat_with_separator(items, sep):
    materialized = list(items)
    if not materialized:
        return ""
    if len(materialized) == 1:
        return materialized[0]
    return sep.join(materialized)
""",

    "task_003_enumerate": """--- solution.py ---
def index_labeled(items, start):
    return [(i, item) for i, item in enumerate(items, start)]
""",

    "task_004_recursion_to_iteration": """--- solution.py ---
def factorial(n):
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError(f"expected int, got {type(n).__name__}")
    if n < 0:
        raise ValueError(f"factorial undefined for negative {n}")
    result = 1
    current = 2
    while current <= n:
        result *= current
        current += 1
    return result
""",

    "task_005_generator": """--- solution.py ---
def countdown(start, stop):
    current = start
    while current > stop:
        yield current
        current -= 1
""",

    "task_006_for_else": """--- solution.py ---
def find_first_matching(items, predicate):
    for item in items:
        if predicate(item):
            return ("found", item)
    return ("not_found", None)
""",

    "task_007_reduce_to_loop": """--- solution.py ---
def weighted_sum(pairs, initial):
    acc = initial
    for wv in pairs:
        acc = acc + wv[0] * wv[1]
    return acc
""",

    "task_008_itertools_product": """--- solution.py ---
from itertools import product


def cartesian_labels(rows, cols, prefix):
    return [f"{prefix}{r}_{c}" for r, c in product(rows, cols)]
""",
}
