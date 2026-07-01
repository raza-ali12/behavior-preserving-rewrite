"""
Partial (partially correct) solutions used by the capability ladder script
to demonstrate graded reward density. Each partial does the refactor
correctly on the happy path but fails one or more edge cases, so it should
score strictly between 0.0 and 1.0.
"""

PARTIAL_SOLUTIONS = {
    "task_001_comprehension": """--- solution.py ---
def transform(items):
    return [item.upper() for item in items if item[0] != "_"]
""",

    "task_002_join": """--- solution.py ---
def concat_with_separator(items, sep):
    return sep.join(items)
""",

    "task_003_enumerate": """--- solution.py ---
def index_labeled(items, start):
    return [(i, item) for i, item in enumerate(items)]
""",

    "task_004_recursion_to_iteration": """--- solution.py ---
def factorial(n):
    if n < 0:
        raise ValueError(f"factorial undefined for negative {n}")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result
""",

    "task_005_generator": """--- solution.py ---
def countdown(start, stop):
    current = start
    while current >= stop:
        yield current
        current -= 1
""",

    "task_006_for_else": """--- solution.py ---
def find_first_matching(items, predicate):
    for item in items:
        if predicate(item):
            return ("found", item)
""",

    "task_007_reduce_to_loop": """--- solution.py ---
def weighted_sum(pairs, initial):
    acc = 0
    for wv in pairs:
        acc = acc + wv[0] * wv[1]
    return acc
""",

    "task_008_itertools_product": """--- solution.py ---
from itertools import product


def cartesian_labels(rows, cols, prefix):
    return [f"{r}_{c}" for r, c in product(list(rows), list(cols))]
""",
}
