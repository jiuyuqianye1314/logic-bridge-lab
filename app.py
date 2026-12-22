from __future__ import annotations

import ast
import base64
from contextlib import contextmanager
from datetime import datetime, timezone
import operator
from pathlib import Path
import re
import signal
import threading
import time
from typing import Any, Dict, List, Tuple

import streamlit as st


# =========================================================
# PAGE CONFIG & ZERO-DATA COMPLIANCE SETTINGS
# =========================================================
st.set_page_config(
    page_title="Logic Bridge Lab",
    page_icon="🌉",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =========================================================
# FUTURE SPLASH / TRANSITION ANIMATION HOOK (DO NOT IMPLEMENT NOW)
# =========================================================
# Reserved asset paths for future splash/transition integration:
# - Sitting mascot asset:  "assets/cat_sit.jpg"
# - Standing mascot asset: "assets/cat_stand.jpg"
# Future hook: render_splash_or_transition_hook() can be invoked right here
# before render_top_header() once transition animations are scheduled.
def render_splash_or_transition_hook() -> None:
    """Placeholder hook for future splash and stage-transition animations."""
    pass


# =========================================================
# PROJECT METADATA, ETHICS NOTICE & PEDAGOGICAL CONSTANTS
# =========================================================
ETHICS_BANNER_TEXT = (
    "Offline Pilot Completed · No Ethics Approval for Data Collection · RAM-Only · Zero Data Collected"
)

STAGES = [
    "1. Start & SRL Contract",
    "2. Bridge Workspace",
    "3. Audit, Reflection & Toolkit",
]

ROLES = {
    "Algorithm Designer": {
        "badge": "ROLE 1 · LOGIC ARCHITECT",
        "focus": "Translate mathematical formulas into invariants, boundary rules, and step-by-step pseudocode before any syntax is written.",
        "third_eye": "Challenges the Coder if variable updates violate mathematical invariants.",
    },
    "Coder": {
        "badge": "ROLE 2 · SYNTAX TRANSLATOR",
        "focus": "Implement the Algorithm Designer's pseudocode cleanly in Python, verify data types (`int` vs `float`, `tuple` vs `list`), and run sandbox tests.",
        "third_eye": "Flags Product Halting Points where syntax errors obscure underlying logic.",
    },
    "Auditor": {
        "badge": "ROLE 3 · THIRD-EYE VERIFIER",
        "focus": "Stress-test edge cases (`0`, negative values, ties), inspect Socratic AI outputs for hallucinations, and verify the 4-stage logic bridge.",
        "third_eye": "Serves as the independent 'Third Eye' preventing blind copy-pasting from GenAI.",
    },
}

FOUR_BRIDGE_STAGES = [
    ("Stage I · Mathematical Logic", "Define formal equations, invariants, and domain constraints."),
    ("Stage II · Algorithmic Decomposition", "Break logic into inputs, loop state transitions, and termination conditions."),
    ("Stage III · Python Implementation", "Map decomposed steps to clean Python control flow and exact return types."),
    ("Stage IV · GenAI Reflection", "Compare human reasoning against Socratic AI feedback and document edge-case lessons."),
]

SAFE_BUILTINS = {
    "abs": abs,
    "min": min,
    "max": max,
    "range": range,
    "len": len,
    "int": int,
    "float": float,
    "str": str,
    "tuple": tuple,
    "list": list,
    "bool": bool,
    "round": round,
    "sum": sum,
    "print": print,
    "enumerate": enumerate,
    "zip": zip,
}

BLOCKED_NAMES = {
    "open", "exec", "eval", "compile", "input", "__import__",
    "globals", "locals", "vars", "dir", "getattr", "setattr",
    "delattr", "help", "quit", "exit", "os", "sys",
    "subprocess", "pathlib", "shutil", "memoryview", "breakpoint",
}

# =========================================================
# 5 BEGINNER-FRIENDLY PROTOTYPE TASKS (MIT PYTHON PILOT)
# =========================================================
PROTOTYPE_TASKS: List[Dict[str, Any]] = [
    {
        "id": "arithmetic_deposit",
        "number": 1,
        "status": "Prototype",
        "domain": "Sequences & Iteration",
        "title": "Task 1: Arithmetic Sequences & Deposit Loop [Prototype]",
        "pain_point": "Students confuse closed-form formulas with off-by-one loop bounds when accumulating monthly deposits.",
        "goal": "Given an initial deposit `a0`, monthly increment `d`, and `months` (`n >= 1`), return the total saved across `n` months.",
        "math_formula": r"a_k = a_0 + (k - 1)d, \quad S_n = \sum_{k=1}^{n} a_k = \frac{n}{2}\left(2a_0 + (n - 1)d\right)",
        "function_name": "total_deposits",
        "starter_code": """def total_deposits(a0, d, months):
    # Stage 1: Mathematical Logic -> sum of n terms starting at a0 with step d
    # TODO: Accumulate total savings over `months` iterations (or closed-form int)
    total = 0
    return total
""",
        "public_tests": [
            {"input": (100, 20, 3), "expected": 360},
            {"input": (50, 0, 4), "expected": 200},
        ],
        "hidden_tests": [
            {"input": (100, 25, 1), "expected": 100},
            {"input": (0, 10, 5), "expected": 100},
        ],
        "hints": [
            "Trace month by month: Month 1 adds `a0`, Month 2 adds `a0 + d`, Month `k` adds `a0 + (k - 1) * d`.",
            "In a `for k in range(months):` loop, the current deposit is `a0 + k * d`.",
            "Verify the boundary case `months == 1`: the total must equal `a0`.",
        ],
        "common_mistakes": [
            "Starting the offset at `1 * d` on the very first month instead of `0 * d`.",
            "Using float division `/` in the closed-form formula and returning a `float` instead of an `int`.",
        ],
    },
    {
        "id": "tiered_pricing",
        "number": 2,
        "status": "Prototype",
        "domain": "Piecewise Functions",
        "title": "Task 2: Piecewise Function & Tiered Pricing [Prototype]",
        "pain_point": "Students forget marginal tier brackets and multiply the entire quantity by the highest tier rate.",
        "goal": "Compute total electricity cost (in HKD) for `units` (`units >= 0`): first 100 units at $1/unit, next 100 units (101–200) at $2/unit, and any units above 200 at $3/unit.",
        "math_formula": r"C(u) = \begin{cases} u & 0 \le u \le 100 \\ 100 + 2(u - 100) & 100 < u \le 200 \\ 300 + 3(u - 200) & u > 200 \end{cases}",
        "function_name": "tiered_bill",
        "starter_code": """def tiered_bill(units):
    # Stage 1: Piecewise domains [0, 100], (100, 200], (200, inf)
    # TODO: Implement marginal tiered pricing and return an integer cost
    pass
""",
        "public_tests": [
            {"input": (80,), "expected": 80},
            {"input": (150,), "expected": 200},
        ],
        "hidden_tests": [
            {"input": (0,), "expected": 0},
            {"input": (250,), "expected": 450},
        ],
        "hints": [
            "Check the lowest bracket first (`if units <= 100:`), then the middle bracket (`elif units <= 200:`).",
            "For `units = 150`, the first 100 units cost `100 * 1`, and only the remaining `50` units cost `$2` each.",
            "For `units > 200`, the first 200 units always cost `100 + 200 = 300`, plus `3 * (units - 200)`.",
        ],
        "common_mistakes": [
            "Writing `return units * 2` when `100 < units <= 200` (flat rate instead of marginal bracket).",
            "Forgetting the exact boundary `units == 100` or `units == 0`.",
        ],
    },
    {
        "id": "euclidean_candies",
        "number": 3,
        "status": "Prototype",
        "domain": "Number Theory & Loops",
        "title": "Task 3: Sharing Candies / Euclidean GCD [Prototype]",
        "pain_point": "Students overwrite `a = b` sequentially before computing `a % b`, destroying the remainder invariant.",
        "goal": "Find the largest equal pack size `g` that divides both `candies_a` and `candies_b` (`a, b >= 0`, not both zero) using the Euclidean algorithm.",
        "math_formula": r"\gcd(a, b) = \gcd(b, a \bmod b), \quad \text{base case: } \gcd(a, 0) = a",
        "function_name": "max_equal_pack",
        "starter_code": """def max_equal_pack(a, b):
    # Stage 1: Invariant gcd(a, b) == gcd(b, a % b) while b != 0
    # TODO: Use simultaneous tuple update `a, b = b, a % b`
    pass
""",
        "public_tests": [
            {"input": (24, 18), "expected": 6},
            {"input": (14, 15), "expected": 1},
        ],
        "hidden_tests": [
            {"input": (12, 0), "expected": 12},
            {"input": (0, 9), "expected": 9},
        ],
        "hints": [
            "Use `while b != 0:` so the loop halts cleanly when no remainder is left.",
            "Update `a` and `b` in one simultaneous Python statement: `a, b = b, a % b`.",
            "Once `b == 0`, return `a`.",
        ],
        "common_mistakes": [
            "Writing `a = b` on line 1 and `b = a % b` on line 2 (which sets `b = 0` immediately).",
            "Returning `b` instead of `a` after the loop terminates.",
        ],
    },
    {
        "id": "simple_probability",
        "number": 4,
        "status": "Prototype",
        "domain": "Combinatorics & Counting",
        "title": "Task 4: Simple Probability & Counting [Prototype]",
        "pain_point": "Students mix up combinations with permutations or forget to guard against impossible draw counts.",
        "goal": "A bag holds `red` and `blue` marbles. Return the probability of drawing 2 red marbles without replacement, rounded to 4 decimals (return `0.0` if total marbles < 2 or `red < 2`).",
        "math_formula": r"P(\text{2 Red}) = \frac{\binom{r}{2}}{\binom{r + b}{2}} = \frac{r(r - 1)}{(r + b)(r + b - 1)}",
        "function_name": "prob_two_red",
        "starter_code": """def prob_two_red(red, blue):
    # Stage 1: Guard impossible draws, then compute favorable / total pairs
    # TODO: Return round(prob, 4)
    pass
""",
        "public_tests": [
            {"input": (3, 2), "expected": 0.3},
            {"input": (4, 0), "expected": 1.0},
        ],
        "hidden_tests": [
            {"input": (1, 5), "expected": 0.0},
            {"input": (0, 0), "expected": 0.0},
        ],
        "hints": [
            "First check boundary conditions: if `red < 2` or `red + blue < 2`, return `0.0`.",
            "Total ways to pick 2 marbles from `n = red + blue` is `n * (n - 1) // 2`.",
            "Favorable ways to pick 2 red marbles is `red * (red - 1) // 2`; divide and apply `round(..., 4)`.",
        ],
        "common_mistakes": [
            "Dividing by zero when `red + blue <= 1`.",
            "Computing with replacement `(red / total) ** 2` instead of without replacement.",
        ],
    },
    {
        "id": "logic_counterexamples",
        "number": 5,
        "status": "Prototype",
        "domain": "Propositional Logic & Edge Cases",
        "title": "Task 5: Logic Truth & Edge-Case Counterexamples [Prototype]",
        "pain_point": "Students confuse material implication (P -> Q) with logical conjunction (P and Q) when auditing specifications.",
        "goal": "Given truth values `(p, q, r)`, evaluate the specification `(P -> Q) and (not R or Q)`. Return `True` if satisfied, or `False` if `(p, q, r)` acts as a counterexample.",
        "math_formula": r"\Phi(P, Q, R) \equiv (\neg P \lor Q) \land (\neg R \lor Q)",
        "function_name": "verify_spec",
        "starter_code": """def verify_spec(p, q, r):
    # Stage 1: Material implication (P -> Q) is equivalent to (not p) or q
    # TODO: Return boolean truth value of (P -> Q) and (not R or Q)
    pass
""",
        "public_tests": [
            {"input": (True, False, False), "expected": False},
            {"input": (False, False, False), "expected": True},
        ],
        "hidden_tests": [
            {"input": (False, False, True), "expected": False},
            {"input": (True, True, True), "expected": True},
        ],
        "hints": [
            "In propositional logic, `P -> Q` is only `False` when `P` is `True` and `Q` is `False`.",
            "Translate `P -> Q` into Python as `(not p) or q`.",
            "Combine both clauses with `and`: `((not p) or q) and ((not r) or q)`.",
        ],
        "common_mistakes": [
            "Writing `p and q` instead of `(not p) or q` for implication (fails vacuous truth when `p` is `False`).",
            "Missing parentheses around `(not p) or q` before applying `and`.",
        ],
    },
]

KNOWLEDGE_GUIDE = [
    {
        "tag": "STAGE I · MATH LOGIC",
        "title": "Invariants & Guard Clauses",
        "summary": "Identify what remains true on every loop step (e.g., `gcd(a, b) == gcd(b, a % b)`) and isolate domain boundaries (`n <= 0`, `b == 0`) before dividing.",
        "snippet": "if total < 2:\n    return 0.0",
    },
    {
        "tag": "STAGE II · DECOMPOSITION",
        "title": "Simultaneous State Updates",
        "summary": "When two variables depend on each other's prior values, Python tuple unpacking updates both simultaneously without temporary-variable bugs.",
        "snippet": "while b != 0:\n    a, b = b, a % b",
    },
    {
        "tag": "STAGE III · PYTHON SYNTAX",
        "title": "Integer (`//`) vs. Float (`/`) Division",
        "summary": "Use `//` for discrete counting and combinatorics so exact integer types are preserved; reserve `/` for continuous probabilities.",
        "snippet": "pairs = n * (n - 1) // 2",
    },
    {
        "tag": "STAGE IV · GENAI AUDIT",
        "title": "Verifying Material Implication & Edge Cases",
        "summary": "GenAI frequently writes happy-path code that misses vacuous truth (`False -> False == True`) or zero-input boundaries. Always test boundary counterexamples.",
        "snippet": "implies_pq = (not p) or q",
    },
]

PROMPT_LIBRARY = [
    {
        "tool": "ChatGPT · Logic Mode",
        "label": "Invariant & Decomposition Prompt",
        "prompt": (
            "I am solving a math-to-Python problem after my 15-minute solo Think phase. "
            "Do NOT write full Python code. Help me check whether my mathematical invariant "
            "and boundary conditions cover all edge cases."
        ),
    },
    {
        "tool": "Gemini · Debug Mode",
        "label": "Trace & Type Mismatch Debugger",
        "prompt": (
            "My Python function fails on a boundary test case. Walk me through a variable "
            "state trace for two iterations and ask me one guiding question to spot the bug myself."
        ),
    },
    {
        "tool": "Auditor · Third-Eye Mode",
        "label": "Hallucination & Counterexample Audit",
        "prompt": (
            "Act as a strict code auditor. Give me two adversarial edge-case inputs that could break "
            "a naive solution to this problem, without revealing the corrected implementation."
        ),
    },
]

EVALUATION_RUBRIC = [
    {
        "criterion": "1. Mathematical Logic Alignment",
        "prototype_indicator": "Formulas, invariants, and domain constraints are explicitly stated before coding.",
        "self_check": "Did I map every variable to its mathematical symbol before touching the editor?",
    },
    {
        "criterion": "2. Algorithmic Decomposition",
        "prototype_indicator": "Step-by-step control flow handles base cases, loops, and termination cleanly.",
        "self_check": "Can I trace 2 iterations by hand and prove the loop terminates?",
    },
    {
        "criterion": "3. Python Implementation & Edge Cases",
        "prototype_indicator": "Code passes both public tests and hidden boundary counterexamples in RAM.",
        "self_check": "Did I test zero, single-element, and vacuous-truth boundary inputs?",
    },
    {
        "criterion": "4. Critical GenAI Reflection & Audit",
        "prototype_indicator": "Student verifies Socratic AI hints independently rather than copy-pasting.",
        "self_check": "Can I explain why every line works without looking at the AI panel?",
    },
]


# =========================================================
# ASSET & HELPER UTILITIES
# =========================================================
def _load_asset_image_base64(rel_path: str) -> str:
    """Read local image asset as base64 data URI; returns empty string if missing."""
    try:
        base_dir = Path(__file__).resolve().parent
        target = base_dir / rel_path
        if not target.exists():
            target = Path(rel_path)
        if target.is_file():
            raw = target.read_bytes()
            encoded = base64.b64encode(raw).decode("ascii")
            suffix = target.suffix.lower()
            mime = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png"
            return f"data:{mime};base64,{encoded}"
    except Exception:
        pass
    return ""


def get_task_by_id(task_id: str) -> Dict[str, Any]:
    for task in PROTOTYPE_TASKS:
        if task["id"] == task_id:
            return task
    return PROTOTYPE_TASKS[0]


def now_utc_str() -> str:
    return datetime.now(timezone.utc).strftime("%H:%M:%S UTC")


# =========================================================
# SAFE RAM-ONLY PYTHON SANDBOX & TEST RUNNER
# =========================================================
class TimeoutException(BaseException):
    pass


@contextmanager
def time_limit(seconds: int = 2):
    def signal_handler(signum, frame):
        raise TimeoutException("Execution timed out (possible infinite loop).")

    can_alarm = (
        hasattr(signal, "SIGALRM")
        and threading.current_thread() is threading.main_thread()
    )
    if can_alarm:
        old_handler = signal.signal(signal.SIGALRM, signal_handler)
        signal.alarm(seconds)
        try:
            yield
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)
    else:
        yield


def validate_ast(tree: ast.AST) -> List[str]:
    errors = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            errors.append("Import statements are disabled in this introductory sandbox.")
        if isinstance(node, ast.Attribute):
            errors.append("Attribute access is disabled in this introductory sandbox.")
        if isinstance(
            node,
            (
                ast.Global,
                ast.Nonlocal,
                ast.ClassDef,
                ast.Lambda,
                ast.Try,
                ast.AsyncFunctionDef,
                ast.AsyncFor,
                ast.AsyncWith,
                ast.Await,
                ast.Yield,
                ast.YieldFrom,
            ),
        ):
            errors.append(f"{type(node).__name__} is not permitted in this sandbox.")
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in BLOCKED_NAMES:
                errors.append(f"Calling `{node.func.id}` is blocked for safety.")
        if isinstance(node, ast.Name):
            if node.id in BLOCKED_NAMES or (node.id.startswith("__") and node.id.endswith("__")):
                errors.append(f"Identifier `{node.id}` is blocked for safety.")
    return list(dict.fromkeys(errors))


def check_result_match(result: Any, expected: Any) -> Tuple[bool, str]:
    if result is None:
        return False, "Function returned `None` (check `return` statement)."
    if isinstance(expected, bool) and not isinstance(result, bool):
        return False, f"Expected boolean (`True`/`False`), got `{type(result).__name__}`."
    if isinstance(expected, int) and not isinstance(expected, bool) and isinstance(result, float):
        return False, "Expected exact `int`, but got `float` (use `//` instead of `/`)."
    if isinstance(expected, float) and isinstance(result, (int, float)):
        return abs(float(result) - expected) < 1e-4, ""
    return (result == expected), ""


def evaluate_task_in_ram(code: str, task: Dict[str, Any]) -> Dict[str, Any]:
    """Execute student code strictly in volatile RAM without writing any files or logs."""
    total_tests = len(task["public_tests"]) + len(task["hidden_tests"])

    if len(code) > 2500:
        return {
            "ok": False,
            "level": "error",
            "message": "Code exceeds the 2,500-character sandbox limit.",
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return {
            "ok": False,
            "level": "error",
            "message": f"SyntaxError at line {exc.lineno}: {exc.msg}",
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    ast_errors = validate_ast(tree)
    if ast_errors:
        return {
            "ok": False,
            "level": "error",
            "message": " | ".join(ast_errors),
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    env: Dict[str, Any] = {"__builtins__": SAFE_BUILTINS}
    try:
        with time_limit(2):
            exec(compile(tree, filename="<ram_sandbox>", mode="exec"), env, env)
    except TimeoutException as exc:
        return {
            "ok": False,
            "level": "error",
            "message": str(exc),
            "passed": 0,
            "total": total_tests,
            "details": [],
        }
    except Exception as exc:
        return {
            "ok": False,
            "level": "error",
            "message": f"Runtime error while loading function: {exc}",
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    fn = env.get(task["function_name"])
    if not callable(fn):
        return {
            "ok": False,
            "level": "error",
            "message": f"Function `{task['function_name']}` was not found.",
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    all_tests = [{**t, "public": True} for t in task["public_tests"]] + [
        {**t, "public": False} for t in task["hidden_tests"]
    ]

    passed = 0
    details = []
    first_note = ""

    for t in all_tests:
        args = t["input"]
        expected = t["expected"]
        note = ""
        try:
            with time_limit(2):
                actual = fn(*args)
            ok, note = check_result_match(actual, expected)
        except TimeoutException:
            actual = "Timed out"
            ok = False
            note = "Loop did not terminate within 2 seconds."
        except ZeroDivisionError:
            actual = "ZeroDivisionError"
            ok = False
            note = "Division by zero on boundary input."
        except Exception as exc:
            actual = f"Error: {exc}"
            ok = False

        if ok:
            passed += 1
        elif not first_note and note:
            first_note = note

        details.append(
            {
                "scope": "Public" if t["public"] else "Hidden Edge Case",
                "input": str(args),
                "expected": str(expected),
                "actual": str(actual),
                "ok": ok,
                "public": t["public"],
            }
        )

    success = passed == total_tests
    if success:
        msg = "Prototype Output Verified in RAM: all public and hidden boundary tests passed."
        level = "correct"
    else:
        failed_pub = [d for d in details if d["public"] and not d["ok"]]
        if failed_pub:
            f = failed_pub[0]
            msg = f"Public check failed on input {f['input']}: expected {f['expected']}, got {f['actual']}."
        else:
            msg = "Public checks passed, but a hidden edge-case boundary test failed."
        if first_note:
            msg = f"{msg} Hint: {first_note}"
        level = "partial"

    return {
        "ok": success,
        "level": level,
        "message": msg,
        "passed": passed,
        "total": total_tests,
        "details": details,
    }


# =========================================================
# SOCRATIC ORANGE CAT AI AGENT (LOCAL SESSION-ONLY PLACEHOLDER)
# =========================================================
def try_eval_arithmetic(user_input: str) -> str | None:
    cleaned = re.sub(r"[=\?\s]+$", "", user_input.strip())
    if not re.fullmatch(r"[0-9\+\-\*/%\(\)\.\s\^]+", cleaned):
        return None
    expr = cleaned.replace("^", "**")
    if not any(op in expr for op in ["+", "-", "*", "/", "%"]):
        return None

    ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def _eval(node: ast.AST) -> float | int:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            lv, rv = _eval(node.left), _eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(rv) > 500:
                raise ValueError("Exponent too large")
            return ops[type(node.op)](lv, rv)
        if isinstance(node, ast.UnaryOp) and type(node.op) in ops:
            return ops[type(node.op)](_eval(node.operand))
        raise ValueError("Unsupported")

    try:
        val = _eval(ast.parse(expr, mode="eval"))
        if isinstance(val, float) and val.is_integer():
            val = int(val)
        return f"**Arithmetic Check:** `{cleaned} = {val}`"
    except Exception:
        return None


def inspect_code_diagnostics(code: str, task: Dict[str, Any]) -> Dict[str, Any]:
    diag = {
        "syntax_error": None,
        "has_return": False,
        "has_print": False,
        "uses_true_div": False,
        "sequential_overwrite": False,
        "is_stub": code.strip() == task["starter_code"].strip(),
    }
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        diag["syntax_error"] = f"line {exc.lineno}: {exc.msg}"
        return diag

    for node in ast.walk(tree):
        if isinstance(node, ast.Return) and node.value is not None:
            diag["has_return"] = True
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print":
            diag["has_print"] = True
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            diag["uses_true_div"] = True
        if isinstance(node, ast.While):
            for idx in range(len(node.body) - 1):
                s1, s2 = node.body[idx], node.body[idx + 1]
                if (
                    isinstance(s1, ast.Assign)
                    and isinstance(s2, ast.Assign)
                    and len(s1.targets) == 1
                    and isinstance(s1.targets[0], ast.Name)
                    and s1.targets[0].id == "a"
                    and isinstance(s1.value, ast.Name)
                    and s1.value.id == "b"
                    and len(s2.targets) == 1
                    and isinstance(s2.targets[0], ast.Name)
                    and s2.targets[0].id == "b"
                ):
                    diag["sequential_overwrite"] = True
    return diag


def agent_reply(user_input: str) -> str:
    """
    Socratic Orange Cat AI Agent placeholder.
    Refuses full answer dumping and provides guiding questions/clues aligned with
    ChatGPT Logic Mode, Gemini Debug Mode, and Auditor Mode.
    """
    task = get_task_by_id(st.session_state.get("selected_task_id", PROTOTYPE_TASKS[0]["id"]))
    code = st.session_state.code_buffers.get(task["id"], task["starter_code"])
    feedback = st.session_state.task_feedback.get(task["id"])
    mode = st.session_state.get("agent_mode", "ChatGPT Logic Mode")
    role = st.session_state.get("active_role", "Algorithm Designer")
    q = user_input.strip()
    ql = q.lower()

    arith = try_eval_arithmetic(q)
    if arith:
        return arith

    diag = inspect_code_diagnostics(code, task)

    # Anti-cheat refusal for full code dumping
    if re.search(
        r"(give|write|show|solve|do).*(full|entire|whole|complete|exact|answer|solution|code)",
        ql,
    ):
        return (
            f"**Socratic Guardrail ({mode} · Active Role: {role}):** I will not dump the full solution code, "
            "because bypassing the Logic-Syntax gap weakens transfer.\n\n"
            f"1. **Math Clue:** Look at `{task['function_name']}` and write down what must hold on a boundary input "
            f"such as `{task['hidden_tests'][0]['input']}`.\n"
            "2. **Your Next Step:** State your one-sentence invariant or update one line in the editor, then click **Run Code**."
        )

    if "audit" in ql or mode == "Auditor Mode":
        edge_a = task["hidden_tests"][0]["input"]
        edge_b = task["hidden_tests"][1]["input"]
        return (
            f"**Auditor Mode · Third-Eye Check on `{task['function_name']}`:**\n"
            f"- **Adversarial Case 1:** What does your logic return when given `{edge_a}`?\n"
            f"- **Adversarial Case 2:** Trace `{edge_b}` step-by-step. Does your return type (`int`, `float`, or `bool`) match the specification?\n"
            "- **Hallucination Check:** Never assume an AI-suggested expression handles zero or vacuous inputs unless verified in the sandbox."
        )

    if "pseudocode" in ql or "translate" in ql:
        return (
            f"**Algorithmic Decomposition Clue ({mode}):**\n"
            "Structure your solution into three short pseudocode blocks before coding:\n"
            "1. **Guard:** Handle boundary inputs at the top (`0`, `1`, or `False` premises).\n"
            "2. **Transform:** Apply the core mathematical relation or loop update.\n"
            "3. **Return:** Output the exact required data type.\n\n"
            "Which of those three blocks are you unsure about right now?"
        )

    if "edge" in ql or "check" in ql:
        edge_in = task["hidden_tests"][0]["input"]
        return (
            f"**Boundary & Edge-Case Prompt ({mode}):**\n"
            f"Test your mental model on `{task['function_name']}{edge_in}` before running the code. "
            "What should the mathematical formula produce, and does your current `if` or `while` condition reach that branch?"
        )

    if diag["syntax_error"]:
        return (
            f"**Gemini Debug Mode · Syntax Clue:** Python flagged `{diag['syntax_error']}`. "
            "Check colons (`:`), matching parentheses, and 4-space indentation around your function body."
        )

    if diag["has_print"] and not diag["has_return"]:
        return (
            "**Gemini Debug Mode · `print()` vs. `return`:** Your function prints a value to stdout "
            "but returns `None` to the test harness. Replace or follow `print(...)` with an explicit `return`."
        )

    if task["id"] == "euclidean_candies" and diag["sequential_overwrite"]:
        return (
            "**Gemini Debug Mode · Variable Overwrite Trap:** Writing `a = b` before `b = a % b` erases the original value of `a`. "
            "How can you update `a` and `b` simultaneously in Python?"
        )

    if task["id"] == "arithmetic_deposit" and diag["uses_true_div"]:
        return (
            "**ChatGPT Logic Mode · Type Check:** Using `/` produces a `float` (e.g., `360.0`), whereas currency deposit counts here expect an exact `int`. "
            "Consider integer division `//` or integer loop accumulation."
        )

    if "stuck" in ql or "hint" in ql:
        return (
            f"**Socratic Hint ({mode}):**\n"
            f"- **Clue:** {task['hints'][0]}\n"
            f"- **Guiding Question:** If you trace `{task['public_tests'][0]['input']}` by hand, what is the intermediate value right before the `return` line?"
        )

    if feedback and not feedback.get("ok"):
        return (
            f"**Diagnostic Clue ({mode}):** {feedback['message']}\n\n"
            "Compare your code line-by-line against the mathematical formula in the left column. Where does the first divergence happen?"
        )

    return (
        f"**Orange Cat Tutor ({mode} · {role}):**\n"
        f"You are working on **{task['title']}**.\n"
        "- Ask me to check your pseudocode invariant, probe a boundary counterexample, or diagnose a test mismatch.\n"
        "- What hypothesis would you like to test first?"
    )


# =========================================================
# SESSION STATE MANAGEMENT (100% VOLATILE RAM)
# =========================================================
def init_session_state() -> None:
    defaults: Dict[str, Any] = {
        "active_stage": STAGES[0],
        "active_role": "Algorithm Designer",
        "srl_contract_signed": False,
        "srl_solo_goal": "",
        "think_timer_start": None,
        "selected_task_id": PROTOTYPE_TASKS[0]["id"],
        "code_buffers": {t["id"]: t["starter_code"] for t in PROTOTYPE_TASKS},
        "task_feedback": {},
        "hint_levels": {t["id"]: 0 for t in PROTOTYPE_TASKS},
        "completed_tasks": [],
        "cat_agent_open": False,
        "agent_mode": "ChatGPT Logic Mode",
        "agent_chat": [],
        "audit_checks": {
            "invariant_verified": False,
            "edge_cases_tested": False,
            "no_blind_copy": False,
            "third_eye_reviewed": False,
        },
        "srl_reflection_notes": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def clear_ram_session() -> None:
    st.session_state.active_stage = STAGES[0]
    st.session_state.active_role = "Algorithm Designer"
    st.session_state.srl_contract_signed = False
    st.session_state.srl_solo_goal = ""
    st.session_state.think_timer_start = None
    st.session_state.selected_task_id = PROTOTYPE_TASKS[0]["id"]
    st.session_state.code_buffers = {t["id"]: t["starter_code"] for t in PROTOTYPE_TASKS}
    st.session_state.task_feedback = {}
    st.session_state.hint_levels = {t["id"]: 0 for t in PROTOTYPE_TASKS}
    st.session_state.completed_tasks = []
    st.session_state.cat_agent_open = False
    st.session_state.agent_mode = "ChatGPT Logic Mode"
    st.session_state.agent_chat = []
    st.session_state.audit_checks = {
        "invariant_verified": False,
        "edge_cases_tested": False,
        "no_blind_copy": False,
        "third_eye_reviewed": False,
    }
    st.session_state.srl_reflection_notes = ""


# =========================================================
# GLOBAL THEME, TYPOGRAPHY & HOVER MICRO-INTERACTIONS CSS
# =========================================================
def inject_global_styles() -> None:
    st.markdown(
        """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .stApp {
            background: radial-gradient(circle at 18% 12%, #131C31 0%, #0B1120 55%, #070B14 100%);
            color: #E2E8F0;
        }
        .block-container {
            padding-top: 1.1rem !important;
            padding-bottom: 2.2rem !important;
            max-width: 1460px !important;
        }

        /* Ethics & Zero-Data Top Banner */
        .ethics-banner {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 10px;
            padding: 0.65rem 1.1rem;
            border-radius: 12px;
            background: rgba(16, 185, 129, 0.12);
            border: 1px solid rgba(52, 211, 153, 0.45);
            color: #A7F3D0;
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0.02em;
            margin-bottom: 1rem;
        }
        .ethics-badge {
            padding: 0.18rem 0.6rem;
            border-radius: 999px;
            background: rgba(6, 78, 59, 0.75);
            border: 1px solid rgba(52, 211, 153, 0.6);
            color: #6EE7B7;
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
        }

        /* Typography Hierarchy */
        .hero-header-card {
            padding: 1.35rem 1.6rem;
            border-radius: 18px;
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.92) 0%, rgba(30, 41, 59, 0.84) 100%);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(99, 102, 241, 0.35);
            box-shadow: 0 14px 34px rgba(2, 6, 23, 0.55);
            margin-bottom: 1rem;
        }
        .eyebrow-badge {
            display: inline-block;
            padding: 0.2rem 0.68rem;
            border-radius: 999px;
            background: rgba(56, 189, 248, 0.15);
            border: 1px solid rgba(56, 189, 248, 0.45);
            color: #7DD3FC;
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 0.45rem;
        }
        .main-gradient-title {
            font-size: clamp(2.4rem, 3.6vw, 3rem);
            font-weight: 900;
            line-height: 1.12;
            margin: 0 0 0.4rem 0;
            background: linear-gradient(90deg, #F8FAFC 0%, #38BDF8 48%, #818CF8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.02em;
        }
        .main-subtitle {
            font-size: 1.04rem;
            font-weight: 500;
            color: #CBD5E1;
            margin: 0;
            line-height: 1.55;
        }

        /* Glassmorphic Cards & Hover Micro-Interactions */
        .glass-card {
            padding: 1.05rem 1.2rem;
            border-radius: 14px;
            background: rgba(15, 23, 42, 0.78);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(71, 85, 105, 0.55);
            box-shadow: 0 8px 24px rgba(2, 6, 23, 0.4);
            margin-bottom: 0.85rem;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .glass-card:hover {
            transform: translateY(-3px) scale(1.02);
            border-color: rgba(56, 189, 248, 0.65);
            box-shadow: 0 12px 28px rgba(56, 189, 248, 0.16);
        }
        .step-card {
            padding: 1rem 1.1rem;
            border-radius: 14px;
            background: rgba(17, 24, 39, 0.85);
            border: 1px solid rgba(59, 130, 246, 0.35);
            height: 100%;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .step-card:hover {
            transform: translateY(-3px) scale(1.02);
            border-color: #38BDF8;
            box-shadow: 0 12px 26px rgba(56, 189, 248, 0.18);
        }
        .chip-badge {
            display: inline-block;
            padding: 0.18rem 0.6rem;
            border-radius: 999px;
            background: rgba(99, 102, 241, 0.18);
            border: 1px solid rgba(129, 140, 248, 0.45);
            color: #C7D2FE;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .chip-badge:hover {
            transform: translateY(-3px) scale(1.02);
            border-color: #818CF8;
            box-shadow: 0 6px 16px rgba(129, 140, 248, 0.25);
        }

        /* Unified Button Hover Micro-Interactions */
        .stButton > button {
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
        }
        .stButton > button:hover {
            transform: translateY(-3px) scale(1.04) !important;
            box-shadow: 0 8px 22px rgba(56, 189, 248, 0.28) !important;
            border-color: #38BDF8 !important;
        }

        /* Workspace Column Headers */
        .col-zone-header {
            padding: 0.5rem 0.85rem;
            border-radius: 10px;
            background: rgba(30, 41, 59, 0.85);
            border-left: 4px solid #38BDF8;
            color: #F1F5F9;
            font-size: 0.82rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.7rem;
        }

        /* VS Code Style Editor Wrapper */
        .vscode-chrome-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.48rem 0.9rem;
            border-radius: 10px 10px 0 0;
            background: #1E293B;
            border: 1px solid #334155;
            border-bottom: none;
            font-size: 0.78rem;
            color: #94A3B8;
        }
        .vscode-dots {
            display: inline-flex;
            gap: 6px;
            margin-right: 8px;
        }
        .vscode-dot {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            display: inline-block;
        }
        div[data-testid="stTextArea"] textarea {
            font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace !important;
            font-size: 0.88rem !important;
            line-height: 1.5 !important;
            background-color: #0F172A !important;
            color: #E2E8F0 !important;
            border: 1px solid #334155 !important;
            border-radius: 0 0 10px 10px !important;
        }

        /* Status Boxes */
        .status-ok {
            padding: 0.75rem 0.95rem;
            border-radius: 10px;
            background: rgba(6, 78, 59, 0.45);
            border: 1px solid #10B981;
            border-left: 5px solid #10B981;
            color: #ECFDF5;
            font-size: 0.88rem;
            margin-bottom: 0.65rem;
        }
        .status-warn {
            padding: 0.75rem 0.95rem;
            border-radius: 10px;
            background: rgba(120, 53, 15, 0.45);
            border: 1px solid #F59E0B;
            border-left: 5px solid #F59E0B;
            color: #FEF3C7;
            font-size: 0.88rem;
            margin-bottom: 0.65rem;
        }
        .status-err {
            padding: 0.75rem 0.95rem;
            border-radius: 10px;
            background: rgba(127, 29, 29, 0.45);
            border: 1px solid #EF4444;
            border-left: 5px solid #EF4444;
            color: #FEE2E2;
            font-size: 0.88rem;
            margin-bottom: 0.65rem;
        }

        /* Dedicated Standing Orange Cat AI Panel */
        .cat-panel-shell {
            padding: 1rem;
            border-radius: 16px;
            background: linear-gradient(160deg, rgba(30, 41, 59, 0.92) 0%, rgba(15, 23, 42, 0.95) 100%);
            border: 1px solid rgba(251, 146, 60, 0.45);
            box-shadow: 0 12px 30px rgba(2, 6, 23, 0.5);
            text-align: center;
            margin-bottom: 0.75rem;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .cat-panel-shell:hover {
            transform: translateY(-3px) scale(1.02);
            border-color: #FB923C;
            box-shadow: 0 14px 32px rgba(251, 146, 60, 0.2);
        }
        .cat-avatar-wrap {
            display: inline-block;
            padding: 8px;
            border-radius: 18px;
            background: rgba(255, 251, 245, 0.94);
            border: 1.5px solid rgba(251, 146, 60, 0.6);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
            animation: catBreatheFloat 2.8s ease-in-out infinite alternate;
            margin-bottom: 0.55rem;
        }
        @keyframes catBreatheFloat {
            0% { transform: translateY(0px) scale(1); }
            100% { transform: translateY(-5px) scale(1.02); }
        }
        .cat-stand-img {
            width: 112px;
            height: auto;
            display: block;
            border-radius: 12px;
            image-rendering: auto;
        }
        .cat-fallback-box {
            width: 108px;
            height: 108px;
            border-radius: 14px;
            background: linear-gradient(135deg, #F97316, #EA580C);
            color: #FFF7ED;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 1.6rem;
        }
        .cat-status-pill {
            display: inline-block;
            padding: 0.2rem 0.68rem;
            border-radius: 999px;
            background: rgba(251, 146, 60, 0.16);
            border: 1px solid rgba(251, 146, 60, 0.5);
            color: #FDBA74;
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.35rem;
        }
        .cat-note {
            font-size: 0.76rem;
            color: #94A3B8;
            line-height: 1.4;
            margin-top: 0.45rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# TOP HEADER, ETHICS BANNER & 3-STAGE NAVIGATION
# =========================================================
def render_top_header() -> None:
    st.markdown(
        f"""
        <div class='ethics-banner'>
            <span>🛡️ {ETHICS_BANNER_TEXT}</span>
            <span class='ethics-badge'>Prototype Environment · Session State Only</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    completed_count = len(st.session_state.completed_tasks)
    st.markdown(
        f"""
        <div class='hero-header-card'>
            <div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;'>
                <span class='eyebrow-badge'>RSLEIHE 2026–27 · HK Department of Mathematics &amp; Information Technology</span>
                <span class='chip-badge'>Active Role: {st.session_state.active_role} · Completed: {completed_count}/{len(PROTOTYPE_TASKS)}</span>
            </div>
            <h1 class='main-gradient-title'>Logic Bridge Lab</h1>
            <p class='main-subtitle'>
                GenAI-Enabled Math-to-Programming Transition Workspace — bridging the Logic-Syntax Gap through
                Think–Pair–GenAI, Self-Regulated Learning (SRL), and Trio Role Rotation.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav1, nav2, nav3, nav4 = st.columns([1.4, 1.4, 1.5, 0.85], gap="small")
    with nav1:
        if st.button(
            "Stage 1 · Start & SRL Contract",
            type="primary" if st.session_state.active_stage == STAGES[0] else "secondary",
            use_container_width=True,
        ):
            st.session_state.active_stage = STAGES[0]
            st.rerun()
    with nav2:
        if st.button(
            "Stage 2 · Bridge Workspace",
            type="primary" if st.session_state.active_stage == STAGES[1] else "secondary",
            use_container_width=True,
        ):
            st.session_state.active_stage = STAGES[1]
            st.rerun()
    with nav3:
        if st.button(
            "Stage 3 · Audit, Reflection & Toolkit",
            type="primary" if st.session_state.active_stage == STAGES[2] else "secondary",
            use_container_width=True,
        ):
            st.session_state.active_stage = STAGES[2]
            st.rerun()
    with nav4:
        if st.button("Reset RAM", help="Wipe all session-only state in RAM", use_container_width=True):
            clear_ram_session()
            st.rerun()


# =========================================================
# STAGE 1: START & SRL CONTRACT
# =========================================================
def render_stage_start_and_srl() -> None:
    st.markdown("### Onboarding: Closing the Logic-Syntax Gap")
    st.write(
        "Introductory mathematics and computing undergraduates often experience high cognitive load and "
        "Product Halting Points when translating formal mathematical specifications into executable Python. "
        "Logic Bridge Lab structures collaboration as a Trio Partnership—Students as Active Co-creators, "
        "Teachers as Learning Designers and Ethical Mentors, and GenAI as a Socratic Cognitive Scaffold."
    )

    s1, s2, s3 = st.columns(3, gap="medium")
    with s1:
        st.markdown(
            """
            <div class='step-card'>
                <span class='eyebrow-badge'>Step 1 · Solo Think (15 Min)</span>
                <h4>Formulate Math Logic First</h4>
                <p style='color:#CBD5E1; font-size:0.9rem; line-height:1.5;'>
                    Commit to 15 minutes of independent reasoning before consulting GenAI. Define invariants,
                    edge cases, and decomposed steps in your own words.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            """
            <div class='step-card'>
                <span class='eyebrow-badge'>Step 2 · Pair &amp; Trio Rotation</span>
                <h4>Activate the Third Eye</h4>
                <p style='color:#CBD5E1; font-size:0.9rem; line-height:1.5;'>
                    Rotate dynamically across <b>Algorithm Designer</b>, <b>Coder</b>, and <b>Auditor</b> so every
                    peer challenges assumptions and prevents blind AI copy-pasting.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            """
            <div class='step-card'>
                <span class='eyebrow-badge'>Step 3 · Socratic GenAI</span>
                <h4>Bridge &amp; Verify in RAM</h4>
                <p style='color:#CBD5E1; font-size:0.9rem; line-height:1.5;'>
                    Use ChatGPT Logic Mode for conceptual structure and Gemini Debug Mode for trace inspection,
                    then verify all boundary tests locally in volatile RAM.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    left_col, right_col = st.columns([1.25, 1.0], gap="large")

    with left_col:
        st.markdown("### Self-Regulated Learning (SRL) Contract")
        st.write(
            "Before opening the coding workspace, set your 15-minute solo Think focus and commit to "
            "reasoning before requesting Socratic AI hints. This contract lives only in browser RAM."
        )

        st.session_state.srl_solo_goal = st.text_input(
            "My 15-Minute Solo Think Hypothesis (Volatile RAM Only)",
            value=st.session_state.srl_solo_goal,
            placeholder="e.g., Identify the loop invariant and check n=0 / n=1 boundary cases before asking the Cat Agent.",
        )

        tcol1, tcol2 = st.columns([1.1, 1.2], gap="small")
        with tcol1:
            if st.button("Start 15-Min Solo Think Timer", use_container_width=True):
                st.session_state.think_timer_start = time.time()
                st.rerun()
        with tcol2:
            if st.session_state.think_timer_start is not None:
                elapsed = int(time.time() - st.session_state.think_timer_start)
                remaining = max(0, 15 * 60 - elapsed)
                mins, secs = divmod(remaining, 60)
                st.info(f"Solo Think Timer Active: **{mins:02d}:{secs:02d}** remaining in current session.")
            else:
                st.caption("Timer not started yet (optional pacing guide for your 15-minute solo phase).")

        st.session_state.srl_contract_signed = st.checkbox(
            "I commit to the 15-minute solo Think-First rule and will audit all GenAI suggestions before trusting them.",
            value=st.session_state.srl_contract_signed,
        )

    with right_col:
        st.markdown("### Trio Partnership Role Selector")
        selected_role = st.radio(
            "Select your current rotation role:",
            options=list(ROLES.keys()),
            index=list(ROLES.keys()).index(st.session_state.active_role),
        )
        if selected_role != st.session_state.active_role:
            st.session_state.active_role = selected_role
            st.rerun()

        role_info = ROLES[st.session_state.active_role]
        st.markdown(
            f"""
            <div class='glass-card'>
                <span class='eyebrow-badge'>{role_info['badge']}</span>
                <h4 style='margin:0.2rem 0 0.4rem 0;'>{st.session_state.active_role}</h4>
                <p style='color:#E2E8F0; font-size:0.9rem; margin-bottom:0.45rem;'>{role_info['focus']}</p>
                <p style='color:#7DD3FC; font-size:0.84rem; margin:0;'><b>Third-Eye Dynamic:</b> {role_info['third_eye']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")
    if st.button("Start Task 1 in Bridge Workspace →", type="primary", use_container_width=True):
        st.session_state.selected_task_id = PROTOTYPE_TASKS[0]["id"]
        st.session_state.active_stage = STAGES[1]
        st.rerun()

    with st.expander("Pilot Context & Teacher Guidance (MIT Introductory Python Courses, Sep–Dec 2026)", expanded=False):
        st.write(
            "This prototype supports introductory Python courses in the Department of Mathematics and Information Technology "
            "(Sep–Dec 2026 pilot context). Instructors act as Learning Designers and Ethical Mentors by pacing the "
            "Think–Pair–GenAI cycle, prompting students to articulate mathematical invariants before syntax generation, "
            "and guiding reflection across teaching-learning, pedagogical-technology, and learning-technology gaps. "
            "Because no institutional ethics approval covers participant data logging, this interface operates strictly "
            "in volatile memory without storing student identifiers or empirical metrics."
        )


# =========================================================
# STAGE 2: BRIDGE WORKSPACE (3-COLUMN IDE & ORANGE CAT AGENT)
# =========================================================
def render_orange_cat_agent_column(task: Dict[str, Any]) -> None:
    st.markdown("<div class='col-zone-header'>Orange Cat AI Agent</div>", unsafe_allow_html=True)

    cat_uri = _load_asset_image_base64("assets/cat_stand.jpg")
    if cat_uri:
        avatar_html = f"<img src='{cat_uri}' alt='Standing Orange Cat AI Agent' class='cat-stand-img' />"
    else:
        avatar_html = "<div class='cat-fallback-box'>CAT<span style='font-size:0.72rem;'>AI AGENT</span></div>"

    is_open = st.session_state.cat_agent_open
    status_text = f"AI Agent · Active ({st.session_state.agent_mode})" if is_open else "AI Agent · Standing By"

    st.markdown(
        f"""
        <div class='cat-panel-shell'>
            <div class='cat-avatar-wrap'>{avatar_html}</div><br>
            <span class='cat-status-pill'>{status_text}</span>
            <div style='font-size:0.86rem; color:#E2E8F0; font-weight:600; margin-top:0.2rem;'>
                Socratic Logic &amp; Debug Tutor
            </div>
            <div class='cat-note'>Agent conversation is session-only and never saved or transmitted.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not is_open:
        if st.button("Open AI Agent / Talk to the Cat Agent", type="primary", use_container_width=True):
            st.session_state.cat_agent_open = True
            st.rerun()
        return

    if st.button("Collapse Agent to Standing Idle", use_container_width=True):
        st.session_state.cat_agent_open = False
        st.rerun()

    mode_choice = st.selectbox(
        "Scaffold Mode",
        options=["ChatGPT Logic Mode", "Gemini Debug Mode", "Auditor Mode"],
        index=["ChatGPT Logic Mode", "Gemini Debug Mode", "Auditor Mode"].index(st.session_state.agent_mode),
        key="cat_mode_selector",
    )
    if mode_choice != st.session_state.agent_mode:
        st.session_state.agent_mode = mode_choice
        st.rerun()

    st.caption("Quick Socratic Prompts:")
    quick_prompts = [
        "I'm stuck",
        "Give a hint, not the answer",
        "Check edge cases",
        "Translate idea to pseudocode",
        "Audit this AI claim",
    ]
    for idx, qp in enumerate(quick_prompts):
        if st.button(qp, key=f"qp_btn_{task['id']}_{idx}", use_container_width=True):
            reply = agent_reply(qp)
            st.session_state.agent_chat.append({"role": "user", "content": qp})
            st.session_state.agent_chat.append({"role": "assistant", "content": reply})
            st.rerun()

    chat_container = st.container(height=270)
    with chat_container:
        if not st.session_state.agent_chat:
            with st.chat_message("assistant"):
                st.markdown(
                    f"Standing by in **{st.session_state.agent_mode}**. Share your mathematical invariant or "
                    f"ask a guiding question about `{task['function_name']}`."
                )
        for msg in st.session_state.agent_chat[-10:]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    user_q = st.chat_input("Ask the Cat Agent a guiding question...", key=f"cat_chat_input_{task['id']}")
    if user_q and user_q.strip():
        cleaned_q = user_q.strip()
        reply = agent_reply(cleaned_q)
        st.session_state.agent_chat.append({"role": "user", "content": cleaned_q})
        st.session_state.agent_chat.append({"role": "assistant", "content": reply})
        st.rerun()

    if st.session_state.agent_chat:
        if st.button("Clear Agent Chat (RAM)", use_container_width=True):
            st.session_state.agent_chat = []
            st.rerun()


def render_stage_bridge_workspace() -> None:
    top_l, top_r = st.columns([2.2, 1.0], gap="medium")
    with top_l:
        task_ids = [t["id"] for t in PROTOTYPE_TASKS]
        chosen_id = st.selectbox(
            "Select Prototype Task",
            options=task_ids,
            index=task_ids.index(st.session_state.selected_task_id),
            format_func=lambda tid: (
                f"{'[Passed] ' if tid in st.session_state.completed_tasks else ''}"
                f"{get_task_by_id(tid)['title']} · {get_task_by_id(tid)['domain']}"
            ),
            label_visibility="collapsed",
        )
        if chosen_id != st.session_state.selected_task_id:
            st.session_state.selected_task_id = chosen_id
            st.rerun()
    with top_r:
        role_switch = st.selectbox(
            "Active Trio Role",
            options=list(ROLES.keys()),
            index=list(ROLES.keys()).index(st.session_state.active_role),
            label_visibility="collapsed",
        )
        if role_switch != st.session_state.active_role:
            st.session_state.active_role = role_switch
            st.rerun()

    task = get_task_by_id(st.session_state.selected_task_id)
    feedback = st.session_state.task_feedback.get(task["id"])

    # 3-Column Layout: Left (~33%), Center (~41%), Right (~26% dedicated Cat AI Agent panel)
    left_col, center_col, right_col = st.columns([1.25, 1.55, 0.98], gap="medium")

    # LEFT COLUMN: TASK & MATH LOGIC
    with left_col:
        st.markdown("<div class='col-zone-header'>1 · Task &amp; Math Logic</div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class='glass-card'>
                <span class='eyebrow-badge'>{task['status']} · {task['domain']}</span>
                <h4 style='margin:0.25rem 0 0.45rem 0;'>{task['title']}</h4>
                <p style='color:#E2E8F0; font-size:0.9rem; margin-bottom:0.5rem;'>{task['goal']}</p>
                <p style='color:#FCA5A5; font-size:0.83rem; margin:0;'><b>Logic-Syntax Pitfall:</b> {task['pain_point']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("**Formal Mathematical Specification**")
        st.latex(task["math_formula"])

        st.markdown("**Public Verification Cases**")
        for case in task["public_tests"]:
            st.markdown(
                f"<div class='glass-card' style='padding:0.55rem 0.85rem; margin-bottom:0.45rem;'>"
                f"<code>{task['function_name']}{case['input']}</code> &rarr; <code>{case['expected']}</code>"
                f"</div>",
                unsafe_allow_html=True,
            )

        with st.expander("4-Stage Logic Bridge Guide", expanded=False):
            for stage_name, stage_desc in FOUR_BRIDGE_STAGES:
                st.markdown(f"**{stage_name}:** {stage_desc}")

    # CENTER COLUMN: VS CODE-STYLE PYTHON SANDBOX
    with center_col:
        st.markdown("<div class='col-zone-header'>2 · Python Sandbox (RAM Only)</div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class='vscode-chrome-bar'>
                <div>
                    <span class='vscode-dots'>
                        <span class='vscode-dot' style='background:#EF4444;'></span>
                        <span class='vscode-dot' style='background:#F59E0B;'></span>
                        <span class='vscode-dot' style='background:#10B981;'></span>
                    </span>
                    <code>{task['function_name']}.py</code> · Python 3 Sandbox
                </div>
                <span>Volatile RAM · Zero Disk Write</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        edited_code = st.text_area(
            "Python Editor",
            value=st.session_state.code_buffers[task["id"]],
            height=265,
            key=f"code_editor_{task['id']}",
            label_visibility="collapsed",
        )
        st.session_state.code_buffers[task["id"]] = edited_code

        b1, b2, b3 = st.columns([1.3, 1.0, 1.0], gap="small")
        with b1:
            if st.button("Run Code & Tests", type="primary", use_container_width=True, key=f"run_{task['id']}"):
                result = evaluate_task_in_ram(edited_code, task)
                st.session_state.task_feedback[task["id"]] = result
                if result["ok"] and task["id"] not in st.session_state.completed_tasks:
                    st.session_state.completed_tasks.append(task["id"])
                st.rerun()
        with b2:
            if st.button("Step Hint", use_container_width=True, key=f"hint_{task['id']}"):
                cur = st.session_state.hint_levels.get(task["id"], 0)
                if cur < len(task["hints"]):
                    st.session_state.hint_levels[task["id"]] = cur + 1
                st.rerun()
        with b3:
            if st.button("Reset Code", use_container_width=True, key=f"reset_{task['id']}"):
                st.session_state.code_buffers[task["id"]] = task["starter_code"]
                st.session_state.hint_levels[task["id"]] = 0
                st.session_state.task_feedback.pop(task["id"], None)
                st.rerun()

        shown_hints = st.session_state.hint_levels.get(task["id"], 0)
        if shown_hints > 0:
            for idx in range(shown_hints):
                st.info(f"**Hint {idx + 1}:** {task['hints'][idx]}")

        st.markdown("**RAM Output Terminal & Verification Table**")
        if not feedback:
            st.caption("Click **Run Code & Tests** to execute public and hidden edge-case tests in local RAM.")
        else:
            lvl = feedback.get("level", "partial")
            if lvl == "correct":
                st.markdown(f"<div class='status-ok'><b>Passed ({feedback['passed']}/{feedback['total']}):</b> {feedback['message']}</div>", unsafe_allow_html=True)
            elif lvl == "error":
                st.markdown(f"<div class='status-err'><b>Error:</b> {feedback['message']}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='status-warn'><b>Partial ({feedback['passed']}/{feedback['total']}):</b> {feedback['message']}</div>", unsafe_allow_html=True)

            details = feedback.get("details", [])
            if details:
                rows = [
                    {
                        "Scope": d["scope"],
                        "Input": d["input"],
                        "Expected": d["expected"],
                        "Actual": d["actual"],
                        "Status": "Pass" if d["ok"] else "Fail",
                    }
                    for d in details
                ]
                st.table(rows)

    # RIGHT COLUMN: DEDICATED STANDING ORANGE CAT AI AGENT PANEL
    with right_col:
        render_orange_cat_agent_column(task)


# =========================================================
# STAGE 3: AUDIT, REFLECTION & TOOLKIT
# =========================================================
def render_stage_audit_and_toolkit() -> None:
    st.markdown("### Auditor Verification, SRL Reflection & Pedagogical Toolkit")
    st.write(
        "Use this workspace to perform a Third-Eye audit on your code and AI interactions, record session-only "
        "reflections, and consult structured prompt templates and self-check rubrics."
    )

    col_audit, col_reflect = st.columns(2, gap="large")

    with col_audit:
        st.markdown("#### Auditor & AI Hallucination Checklist")
        st.caption("Local self-check only — nothing is logged or transmitted.")
        checks = st.session_state.audit_checks
        checks["invariant_verified"] = st.checkbox(
            "Mathematical invariant holds before and after every loop iteration.",
            value=checks["invariant_verified"],
        )
        checks["edge_cases_tested"] = st.checkbox(
            "Boundary inputs (`0`, `1`, empty/vacuous truth) were tested independently.",
            value=checks["edge_cases_tested"],
        )
        checks["no_blind_copy"] = st.checkbox(
            "Zero code was copied blindly from GenAI without line-by-line explanation.",
            value=checks["no_blind_copy"],
        )
        checks["third_eye_reviewed"] = st.checkbox(
            "Third-Eye peer/auditor review completed across our Trio Partnership.",
            value=checks["third_eye_reviewed"],
        )
        passed_checks = sum(1 for v in checks.values() if v)
        st.markdown(
            f"<div class='glass-card'><b>Local Audit Readiness:</b> {passed_checks}/4 checks confirmed in RAM.</div>",
            unsafe_allow_html=True,
        )

    with col_reflect:
        st.markdown("#### Volatile SRL Reflection Scratchpad")
        st.caption("Session-only scratchpad in RAM. Clears automatically when this browser session ends.")
        st.session_state.srl_reflection_notes = st.text_area(
            "Reflection on Logic-Syntax Gap & GenAI Scaffolding",
            value=st.session_state.srl_reflection_notes,
            height=155,
            placeholder=(
                "1. Which mathematical concept was hardest to express in Python?\n"
                "2. How did ChatGPT Logic Mode vs. Gemini Debug Mode support your reasoning?\n"
                "3. What edge case did the Auditor catch?"
            ),
        )

    st.markdown("---")
    st.markdown("#### Prompt Templates Library")
    p_cols = st.columns(3, gap="medium")
    for idx, item in enumerate(PROMPT_LIBRARY):
        with p_cols[idx]:
            st.markdown(
                f"""
                <div class='glass-card'>
                    <span class='eyebrow-badge'>{item['tool']}</span>
                    <h4 style='margin:0.2rem 0 0.4rem 0;'>{item['label']}</h4>
                    <p style='color:#CBD5E1; font-size:0.86rem; line-height:1.45;'>{item['prompt']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("#### 4-Stage Knowledge Guide")
    k_cols = st.columns(2, gap="medium")
    for idx, item in enumerate(KNOWLEDGE_GUIDE):
        with k_cols[idx % 2]:
            st.markdown(
                f"""
                <div class='glass-card'>
                    <span class='eyebrow-badge'>{item['tag']}</span>
                    <h4 style='margin:0.2rem 0 0.35rem 0;'>{item['title']}</h4>
                    <p style='color:#CBD5E1; font-size:0.88rem; margin-bottom:0.5rem;'>{item['summary']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.code(item["snippet"], language="python")

    st.markdown("#### Local Self-Check Rubric (Prototype Evaluation Framework)")
    st.caption(
        "Designed as a local formative self-check rubric aligned with validated SRL and computational-thinking "
        "constructs. No scores are recorded or aggregated."
    )
    st.table(
        [
            {
                "Criterion": r["criterion"],
                "Prototype Output Indicator": r["prototype_indicator"],
                "Student Self-Check Question": r["self_check"],
            }
            for r in EVALUATION_RUBRIC
        ]
    )

    st.markdown("#### Prototype Output vs. Validated Output & Gap Reflections")
    g1, g2 = st.columns(2, gap="medium")
    with g1:
        st.markdown(
            """
            <div class='glass-card'>
                <span class='eyebrow-badge'>Artifact Status Distinction</span>
                <h4>Prototype Output vs. Validated Output</h4>
                <p style='color:#CBD5E1; font-size:0.89rem; line-height:1.55;'>
                    <b>Prototype Output:</b> Formative code, pseudocode, and Socratic agent dialogue generated inside
                    this RAM-only sandbox during exploratory learning.<br><br>
                    <b>Validated Output:</b> Solutions that pass all public and hidden boundary counterexamples and
                    survive independent Auditor verification. Neither output is stored or used for empirical measurement.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with g2:
        st.markdown(
            """
            <div class='glass-card'>
                <span class='eyebrow-badge'>Ethics &amp; Pedagogical Reflections</span>
                <h4>Addressing Three Core Educational Gaps</h4>
                <p style='color:#CBD5E1; font-size:0.89rem; line-height:1.55;'>
                    <b>Teaching–Learning Gap:</b> Bridges abstract lecture proofs and concrete Python syntax.<br>
                    <b>Pedagogical–Technology Gap:</b> Constrains GenAI to Socratic scaffolding rather than answer dumping.<br>
                    <b>Learning–Technology Gap:</b> Enforces a 15-minute solo Think contract before AI consultation.<br><br>
                    <b>Zero-Data Notice:</b> Offline pilot completed in MIT introductory Python courses (Sep–Dec 2026) with no
                    ethics approval for data collection; zero participant data is collected or retained.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# MAIN APPLICATION ENTRYPOINT
# =========================================================
def main() -> None:
    init_session_state()
    inject_global_styles()
    render_splash_or_transition_hook()
    render_top_header()

    current_stage = st.session_state.active_stage
    if current_stage == STAGES[0]:
        render_stage_start_and_srl()
    elif current_stage == STAGES[1]:
        render_stage_bridge_workspace()
    elif current_stage == STAGES[2]:
        render_stage_audit_and_toolkit()
    else:
        render_stage_start_and_srl()


if __name__ == "__main__":
    main()
