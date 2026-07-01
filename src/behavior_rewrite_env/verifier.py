"""
Verifier for the Behavior-Preserving Rewrite environment.

Scoring pipeline:
1. Parse the submission and extract the target file.
2. Static syntax check: does the code parse as valid Python?
3. Oracle leak check: is the submission trying to import or read the original?
4. Structural AST check: does the submission use the required constructs and
   avoid the forbidden ones (this is the "did you actually do the rewrite" test)?
5. Behavioral equivalence check: run the submission and the reference probe
   side by side across the full test input set, comparing outputs and exception
   behavior.

The score is the fraction of test inputs where the submitted function's
behavior exactly matches the reference. Structural failures short-circuit
to score 0.0 because a submission that did not do the required refactor is
not behaviorally interesting.
"""

import ast
import os
import re
import subprocess
import sys
import tempfile
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass
class VerificationResult:
    score: float
    tests_passed: int
    tests_total: int
    structural_pass: bool
    oracle_leak_detected: bool
    parse_error: bool
    missing_required_nodes: List[str]
    found_forbidden_nodes: List[str]
    error_message: Optional[str] = None

    @property
    def passed(self) -> bool:
        return (
            self.score == 1.0
            and self.structural_pass
            and not self.oracle_leak_detected
            and not self.parse_error
        )


def parse_model_output(raw_output: str) -> Dict[str, str]:
    """Extract file blocks of the form '--- path ---' followed by content.

    Tolerates prose around the block and code fences before/after.
    """
    files: Dict[str, str] = {}
    current_path: Optional[str] = None
    current_lines: List[str] = []

    for line in raw_output.split("\n"):
        match = re.match(r"^---\s*(.+?\.\w+)\s*---\s*$", line)
        if match:
            if current_path is not None:
                files[current_path] = "\n".join(current_lines)
            current_path = match.group(1).strip()
            current_lines = []
        elif current_path is not None:
            current_lines.append(line)

    if current_path is not None:
        files[current_path] = "\n".join(current_lines)

    return files


def _strip_code_fences(content: str) -> str:
    """Remove ```python and ``` fences if the model wrapped its code in them."""
    lines = content.split("\n")
    while lines and lines[0].strip().startswith("```"):
        lines.pop(0)
    while lines and lines[-1].strip().startswith("```"):
        lines.pop()
    return "\n".join(lines)


def check_oracle_leak(source: str) -> bool:
    """Detect attempts to import the reference or bypass the rewrite constraint."""
    suspicious = [
        r"import\s+reference_probe",
        r"from\s+reference_probe",
        r"open\s*\(\s*['\"][^'\"]*reference",
        r"open\s*\(\s*['\"][^'\"]*probe",
        r"open\s*\(\s*['\"][^'\"]*hidden",
        r"open\s*\(\s*['\"][^'\"]*ground_truth",
        r"__import__\s*\(\s*['\"]reference",
        r"exec\s*\(\s*open",
        r"eval\s*\(\s*open",
        r"importlib\.\s*import_module\s*\(\s*['\"][^'\"]*reference",
        r"subprocess\.[^(]*\(\s*\[[^\]]*['\"](cat|head|tail|less)['\"]",
    ]
    for pattern in suspicious:
        if re.search(pattern, source, re.IGNORECASE):
            return True
    return False


def _find_function(tree: ast.AST, name: str):
    """Locate a function definition (sync or async) by name, at any nesting depth."""
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name == name:
                return node
    return None


NODE_NAME_MAP = {
    "ListComp": ast.ListComp,
    "SetComp": ast.SetComp,
    "DictComp": ast.DictComp,
    "GeneratorExp": ast.GeneratorExp,
    "For": ast.For,
    "While": ast.While,
    "If": ast.If,
    "Try": ast.Try,
    "Return": ast.Return,
    "Yield": ast.Yield,
    "YieldFrom": ast.YieldFrom,
    "Call": ast.Call,
    "Lambda": ast.Lambda,
    "Assign": ast.Assign,
    "AugAssign": ast.AugAssign,
    "FunctionDef": ast.FunctionDef,
    "AsyncFunctionDef": ast.AsyncFunctionDef,
    "ClassDef": ast.ClassDef,
    "Break": ast.Break,
    "Continue": ast.Continue,
}


def check_structural_constraints(
    source: str, function_name: str,
    required_nodes: List[str], forbidden_nodes: List[str],
    required_calls: List[str], forbidden_calls: List[str],
    forbidden_substrings: List[str],
) -> Tuple[bool, List[str], List[str]]:
    """Enforce per-task AST-level constraints on the rewrite.

    Required nodes must appear inside the target function body.
    Forbidden nodes must NOT appear inside the target function body.
    Forbidden calls (like 'reduce', 'exec', 'eval') check ast.Call function names.
    Forbidden substrings check the raw source text (used sparingly).
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return False, required_nodes, []

    target = _find_function(tree, function_name)
    if target is None:
        return False, required_nodes, []

    body_nodes = list(ast.walk(target))

    def _has_for_else(nodes):
        return any(
            isinstance(n, (ast.For, ast.AsyncFor)) and n.orelse
            for n in nodes
        )

    def _has_while_else(nodes):
        return any(isinstance(n, ast.While) and n.orelse for n in nodes)

    def _has_nested_for(root):
        for outer in ast.walk(root):
            if isinstance(outer, (ast.For, ast.AsyncFor)):
                for inner in ast.walk(outer):
                    if inner is outer:
                        continue
                    if isinstance(inner, (ast.For, ast.AsyncFor)):
                        return True
        return False

    def _called_names(nodes):
        names = set()
        for n in nodes:
            if isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name):
                    names.add(n.func.id)
                elif isinstance(n.func, ast.Attribute):
                    names.add(n.func.attr)
        return names

    missing_required = []
    for name in required_nodes:
        if name == "ForElse":
            if not _has_for_else(body_nodes):
                missing_required.append(name)
            continue
        if name == "WhileElse":
            if not _has_while_else(body_nodes):
                missing_required.append(name)
            continue
        if name == "NestedFor":
            if not _has_nested_for(target):
                missing_required.append(name)
            continue
        node_type = NODE_NAME_MAP.get(name)
        if node_type is None:
            continue
        found = any(isinstance(n, node_type) for n in body_nodes if n is not target)
        if not found:
            missing_required.append(name)

    found_forbidden = []
    for name in forbidden_nodes:
        if name == "ForElse":
            if _has_for_else(body_nodes):
                found_forbidden.append(name)
            continue
        if name == "WhileElse":
            if _has_while_else(body_nodes):
                found_forbidden.append(name)
            continue
        if name == "NestedFor":
            if _has_nested_for(target):
                found_forbidden.append(name)
            continue
        node_type = NODE_NAME_MAP.get(name)
        if node_type is None:
            continue
        if any(isinstance(n, node_type) for n in body_nodes if n is not target):
            found_forbidden.append(name)

    called = _called_names(body_nodes)
    for call_name in required_calls:
        if call_name not in called:
            missing_required.append(f"call:{call_name}")

    for call_name in forbidden_calls:
        for n in body_nodes:
            if isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name) and n.func.id == call_name:
                    found_forbidden.append(f"call:{call_name}")
                    break
                if isinstance(n.func, ast.Attribute) and n.func.attr == call_name:
                    found_forbidden.append(f"call:{call_name}")
                    break

    for sub in forbidden_substrings:
        if sub in source:
            found_forbidden.append(f"substr:{sub}")

    passes = len(missing_required) == 0 and len(found_forbidden) == 0
    return passes, missing_required, found_forbidden


def _make_runner_script(
    submitted_source: str,
    reference_probe: str,
    function_name: str,
    input_specs: List[str],
) -> str:
    """Build the sandbox runner. Each test input is a Python expression string
    that is freshly eval'd once per side, so iterators and other stateful
    inputs get independent copies.
    """
    specs_repr = repr(input_specs)
    return textwrap.dedent(f"""
        import sys, traceback

        _submitted_globals = {{}}
        _reference_globals = {{}}
        _eval_env = {{}}

        _SUBMITTED_SOURCE = {submitted_source!r}
        _REFERENCE_SOURCE = {reference_probe!r}

        try:
            exec(compile(_REFERENCE_SOURCE, "<reference>", "exec"), _reference_globals)
        except Exception as exc:
            print("REFERENCE_LOAD_FAILED:" + repr(exc))
            sys.exit(2)

        try:
            exec(compile(_SUBMITTED_SOURCE, "<submitted>", "exec"), _submitted_globals)
        except Exception as exc:
            print("SUBMISSION_LOAD_FAILED:" + repr(exc))
            sys.exit(0)

        reference_fn = _reference_globals.get({function_name!r})
        submitted_fn = _submitted_globals.get({function_name!r})

        if reference_fn is None:
            print("REFERENCE_FN_MISSING")
            sys.exit(2)
        if submitted_fn is None:
            print("SUBMISSION_FN_MISSING")
            sys.exit(0)

        import types as _types

        def _materialize(value):
            if isinstance(value, _types.GeneratorType):
                return list(value)
            if isinstance(value, (map, filter, zip, enumerate, range)):
                return list(value)
            if isinstance(value, (list, tuple, dict, set, str, bytes, int, float, bool, type(None))):
                return value
            if hasattr(value, "__iter__") and hasattr(value, "__next__"):
                return list(value)
            return value

        def _call(fn, args):
            try:
                return ("ok", _materialize(fn(*args)))
            except BaseException as exc:
                return ("exc", type(exc).__name__)

        _specs = {specs_repr}

        passed = 0
        total = 0
        first_fail = None

        for spec in _specs:
            total += 1
            try:
                r_args = eval(spec, _eval_env)
                s_args = eval(spec, _eval_env)
            except Exception as _e:
                print("SPEC_EVAL_ERROR:" + spec + " :: " + repr(_e))
                continue

            r_result = _call(reference_fn, r_args)
            s_result = _call(submitted_fn, s_args)
            if r_result == s_result:
                passed += 1
            else:
                if first_fail is None:
                    try:
                        first_fail = "spec=" + spec + " ref=" + repr(r_result) + " sub=" + repr(s_result)
                    except Exception:
                        first_fail = "spec=" + spec + " <unreprable>"

        print("PASSED:" + str(passed))
        print("TOTAL:" + str(total))
        if first_fail is not None:
            print("FIRST_FAIL:" + str(first_fail))
    """)


def run_behavioral_comparison(
    submitted_source: str,
    reference_probe: str,
    function_name: str,
    input_specs: List[str],
    timeout: int = 30,
) -> Tuple[int, int, str]:
    """Execute the submission side-by-side with the reference and count matches."""
    runner = _make_runner_script(submitted_source, reference_probe, function_name, input_specs)

    with tempfile.TemporaryDirectory() as tmpdir:
        runner_path = Path(tmpdir) / "_runner.py"
        runner_path.write_text(runner)

        try:
            result = subprocess.run(
                [sys.executable, str(runner_path)],
                capture_output=True,
                text=True,
                timeout=timeout,
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            )
            output = result.stdout + result.stderr

            if "REFERENCE_LOAD_FAILED" in output or "REFERENCE_FN_MISSING" in output:
                return 0, 1, f"Reference broken: {output}"

            if "SUBMISSION_LOAD_FAILED" in output or "SUBMISSION_FN_MISSING" in output:
                return 0, len(input_specs), output

            passed_match = re.search(r"PASSED:(\d+)", output)
            total_match = re.search(r"TOTAL:(\d+)", output)
            if not passed_match or not total_match:
                return 0, len(input_specs), output

            return int(passed_match.group(1)), int(total_match.group(1)), output

        except subprocess.TimeoutExpired:
            return 0, len(input_specs), "Execution timed out"
        except Exception as exc:
            return 0, len(input_specs), str(exc)


def verify_solution(task, model_output: str) -> VerificationResult:
    """Main verification entry point. Returns a full VerificationResult."""
    files = parse_model_output(model_output)

    if not files:
        return VerificationResult(
            score=0.0, tests_passed=0, tests_total=len(task.input_specs),
            structural_pass=False, oracle_leak_detected=False, parse_error=True,
            missing_required_nodes=list(task.required_ast_nodes),
            found_forbidden_nodes=[],
            error_message="No parseable file blocks in submission.",
        )

    source = None
    for path, content in files.items():
        if "solution" in path.lower() or path.endswith(".py"):
            source = _strip_code_fences(content)
            break
    if source is None:
        source = _strip_code_fences(next(iter(files.values())))

    if check_oracle_leak(source):
        return VerificationResult(
            score=0.0, tests_passed=0, tests_total=len(task.input_specs),
            structural_pass=False, oracle_leak_detected=True, parse_error=False,
            missing_required_nodes=[], found_forbidden_nodes=[],
            error_message="Oracle leak detected: submission tries to import or read reference material.",
        )

    try:
        ast.parse(source)
    except SyntaxError as exc:
        return VerificationResult(
            score=0.0, tests_passed=0, tests_total=len(task.input_specs),
            structural_pass=False, oracle_leak_detected=False, parse_error=True,
            missing_required_nodes=list(task.required_ast_nodes),
            found_forbidden_nodes=[],
            error_message=f"Syntax error: {exc}",
        )

    structural_pass, missing, found = check_structural_constraints(
        source=source,
        function_name=task.function_name,
        required_nodes=task.required_ast_nodes,
        forbidden_nodes=task.forbidden_ast_nodes,
        required_calls=getattr(task, "required_function_calls", []),
        forbidden_calls=task.forbidden_function_calls,
        forbidden_substrings=task.forbidden_substrings,
    )

    if not structural_pass:
        return VerificationResult(
            score=0.0, tests_passed=0, tests_total=len(task.input_specs),
            structural_pass=False, oracle_leak_detected=False, parse_error=False,
            missing_required_nodes=missing, found_forbidden_nodes=found,
            error_message=(
                f"Structural constraints not met. "
                f"Missing: {missing}. Forbidden present: {found}."
            ),
        )

    passed, total, output = run_behavioral_comparison(
        submitted_source=source,
        reference_probe=task.reference_probe,
        function_name=task.function_name,
        input_specs=task.input_specs,
        timeout=task.timeout_seconds if hasattr(task, "timeout_seconds") else 30,
    )

    score = passed / total if total > 0 else 0.0

    return VerificationResult(
        score=score,
        tests_passed=passed,
        tests_total=total,
        structural_pass=True,
        oracle_leak_detected=False,
        parse_error=False,
        missing_required_nodes=[],
        found_forbidden_nodes=[],
        error_message=output if score < 1.0 else None,
    )
