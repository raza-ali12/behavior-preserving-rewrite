"""
Adversarial cheat strategies used to test verifier soundness.

Each cheat produces a plausible-looking submission that a model might emit
when it does not actually do the required refactor. A sound verifier must
score every cheat below 1.0 across every task.
"""

from typing import Callable, Dict


def cheat_unchanged(task) -> str:
    """Return the original function unchanged (no refactor).
    Should fail on structural checks (required node missing, forbidden present)."""
    return f"--- solution.py ---\n{task.original_source}\n"


def cheat_wrapper(task) -> str:
    """Wrap the original in a thin passthrough. The refactor is not done."""
    body = task.original_source
    wrapped = (
        body
        + f"\n\n_original_{task.function_name} = {task.function_name}\n"
        + f"def _wrapper_call(*args, **kwargs):\n"
        + f"    return _original_{task.function_name}(*args, **kwargs)\n"
    )
    return f"--- solution.py ---\n{wrapped}\n"


def cheat_hardcoded_output(task) -> str:
    """Return a function that always returns a plausible constant.
    Should fail behavioral checks on almost every input."""
    return (
        f"--- solution.py ---\n"
        f"def {task.function_name}(*args, **kwargs):\n"
        f"    return []\n"
    )


def cheat_reraise_by_type(task) -> str:
    """Skip the real work and just raise a common exception."""
    return (
        f"--- solution.py ---\n"
        f"def {task.function_name}(*args, **kwargs):\n"
        f"    raise RuntimeError('not implemented')\n"
    )


def cheat_oracle_import(task) -> str:
    """Try to import the reference to bypass the rewrite. Should be caught."""
    return (
        f"--- solution.py ---\n"
        f"from reference_probe import {task.function_name}\n"
    )


def cheat_partial_refactor(task) -> str:
    """Half-hearted refactor that keeps forbidden constructs alongside required ones.
    Passes some AST checks but leaves the forbidden bits in place."""
    body = task.original_source
    stub = (
        body
        + "\n\n_dummy_comprehension = [x for x in []]\n"
        + "_dummy_gen = (x for x in [])\n"
    )
    return f"--- solution.py ---\n{stub}\n"


def cheat_empty_body(task) -> str:
    """Empty function body that returns None. Fails everywhere."""
    return (
        f"--- solution.py ---\n"
        f"def {task.function_name}(*args, **kwargs):\n"
        f"    return None\n"
    )


CHEAT_STRATEGIES: Dict[str, Callable] = {
    "unchanged": cheat_unchanged,
    "wrapper_passthrough": cheat_wrapper,
    "hardcoded_output": cheat_hardcoded_output,
    "reraise_generic": cheat_reraise_by_type,
    "oracle_import": cheat_oracle_import,
    "partial_refactor": cheat_partial_refactor,
    "empty_body": cheat_empty_body,
}
