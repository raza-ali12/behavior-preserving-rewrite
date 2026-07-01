"""
Task 005: Convert a class-based iterator into a generator function while
preserving iteration semantics, including StopIteration behavior and
independence of multiple iterators.

Difficulty: Medium-Hard
Rewrite type: class iterator -> generator function
"""

from behavior_rewrite_env.types import TaskInstance


def create_task() -> TaskInstance:
    original_source = '''
class _CountDownIterator:
    def __init__(self, start, stop):
        self._current = start
        self._stop = stop

    def __iter__(self):
        return self

    def __next__(self):
        if self._current <= self._stop:
            raise StopIteration
        self._current -= 1
        return self._current + 1


def countdown(start, stop):
    """Yield integers counting down from start down to stop+1 inclusive.

    If start <= stop, yields nothing.
    Non-integer args raise TypeError from the comparison or arithmetic.
    Each call to countdown produces a fresh independent iterator.
    """
    return _CountDownIterator(start, stop)
'''.strip()

    reference_probe = original_source + """

def _materialize(gen):
    return list(gen)
"""

    input_specs = [
        '(5, 0)',
        '(0, 0)',
        '(1, 0)',
        '(3, 3)',
        '(10, 5)',
        '(100, 95)',
        '(0, -5)',
        '(-1, -5)',
        '(5, 10)',
        '(2, 1)',
        '(1000, 999)',
        '(5.5, 0)',
        '(5, 0.5)',
    ]

    return TaskInstance(
        task_id="task_005_generator",
        instruction=(
            "Rewrite the function `countdown` to use a Python generator "
            "function (a function with `yield`) instead of the class-based "
            "iterator. The rewritten `countdown` must still be callable in "
            "the same way and produce the same sequence when iterated. "
            "Remove the `_CountDownIterator` class entirely. Preserve the "
            "same exception behavior on non-numeric inputs. The rewritten "
            "function must contain a `yield` statement and must not define "
            "or use any custom iterator class."
        ),
        original_source=original_source,
        function_name="countdown",
        input_specs=input_specs,
        reference_probe=reference_probe,
        required_ast_nodes=["Yield"],
        forbidden_ast_nodes=["ClassDef"],
        forbidden_function_calls=["_CountDownIterator"],
        forbidden_substrings=["_CountDownIterator"],
        difficulty="medium-hard",
    )
