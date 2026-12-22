from __future__ import annotations

import ast
import base64
from contextlib import contextmanager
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
    page_icon="🐱",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =========================================================
# FUTURE SPLASH & TRANSITION ANIMATION HOOK (DO NOT IMPLEMENT NOW)
# =========================================================
# Reserved local assets for future opening splash and desktop-to-VS-Code transition:
# - Sitting mascot asset:  "assets/cat_sit.jpg"
# - Standing mascot asset: "assets/cat_stand.jpg"
# Future splash & desktop-to-VS-Code transition animations will hook into
# `render_splash_or_transition_hook()` right before `render_top_shell()`.
def render_splash_or_transition_hook() -> None:
    """Clean placeholder hook for future splash and desktop-to-VS-Code animations."""
    pass


# =========================================================
# LOCKED PROJECT TERMINOLOGY, ETHICS & FRAMEWORK CONSTANTS
# =========================================================
PROJECT_FULL_TITLE = (
    "GenAI-Enabled Math to Programming Transition for HK Department of Mathematics "
    "and Information Technology Undergraduates"
)

ETHICS_BANNER_TEXT = (
    "Offline Pilot Completed · No Ethics Approval for Data Collection · RAM-Only · Zero Participant Data Collected"
)

STAGES = [
    "Stage 1 · Home & SRL Contract",
    "Stage 2 · Bridge Workspace",
    "Stage 3 · Audit & Reflection",
]

TRIO_ROLES = {
    "Algorithm Designer": {
        "short": "Maps mathematical logic into invariants and decomposed steps before coding.",
        "detail": (
            "Leads Stage 1 (Mathematical Logic) and Stage 2 (Algorithmic Decomposition) during the "
            "15-minute solo and pair phases so high cognitive load does not trigger Production Halting Points."
        ),
        "third_eye": "Verifies that code structure preserves the underlying mathematical invariant.",
    },
    "Coder": {
        "short": "Translates decomposed logic into clean Python and checks types in the sandbox.",
        "detail": (
            "Leads Stage 3 (Python Implementation), translating agreed pseudocode into readable Python "
            "syntax and testing edge cases in volatile RAM."
        ),
        "third_eye": "Flags syntax-induced Production Halting Points for targeted Gemini (3.1 Pro) debugging.",
    },
    "Auditor": {
        "short": "Acts as the independent 'Third Eye' to audit AI output and boundary counterexamples.",
        "detail": (
            "Leads Stage 4 (GenAI Reflection) and academic integrity checks—verifying boundary inputs, "
            "auditing AI claims within the Zone of Proximal Development (ZPD), and preventing unmarked AI code."
        ),
        "third_eye": "Enforces the SRL Contract against blind copy-pasting from GenAI.",
    },
}

FOUR_TASK_STAGES = [
    ("1. Mathematical Logic", "Define everyday or formal invariants, domain constraints, and boundary conditions."),
    ("2. Algorithmic Decomposition", "Break the logic into ordered step-by-step actions before writing syntax."),
    ("3. Python Implementation", "Translate decomposed steps into clean Python control flow and exact return types."),
    ("4. GenAI Reflection", "Audit Socratic AI feedback, document AI-use reasoning, and verify counterexamples."),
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
# 5 BEGINNER-FRIENDLY PROTOTYPE BRIDGE TASKS (FROM 20-TASK ROADMAP)
# =========================================================
PROTOTYPE_TASKS: List[Dict[str, Any]] = [
    {
        "id": "pocket_money_sequence",
        "number": 1,
        "status": "Prototype",
        "domain": "SBL · Sequences & Deposit Loop",
        "title": "Bridge Task 1: Weekly Pocket Money Deposit Loop",
        "goal": (
            "Scenario (SBL): You save `start` dollars in Week 1, and each following week you add `step` "
            "more dollars than the week before. Return the total savings after `weeks` weeks."
        ),
        "simple_formula": "Week k deposit = start + (k - 1) * step  |  Total = sum across k = 1..weeks",
        "formal_latex": r"d_k = a_0 + (k - 1)\Delta, \quad S_n = \sum_{k=1}^{n} d_k = \frac{n}{2}\left(2a_0 + (n - 1)\Delta\right)",
        "example_table": [
            {"Week": "Week 1", "Deposit Added": "$10", "Running Total": "$10"},
            {"Week": "Week 2", "Deposit Added": "$10 + $5 = $15", "Running Total": "$25"},
            {"Week": "Week 3", "Deposit Added": "$10 + $10 = $20", "Running Total": "$45"},
        ],
        "watch_out": "Week 1 starts with `0 * step` added, and `weeks == 0` must return `0`.",
        "function_name": "total_deposits",
        "starter_code": """def total_deposits(start, step, weeks):
    # Stage 1 -> 2 -> 3: Start at total = 0, add (start + w * step) for w in 0..weeks-1
    total = 0
    # TODO: Write your loop below
    return total
""",
        "public_tests": [
            {"input": (10, 5, 3), "expected": 45},
            {"input": (20, 0, 4), "expected": 80},
        ],
        "hidden_tests": [
            {"input": (15, 10, 1), "expected": 15},
            {"input": (10, 5, 0), "expected": 0},
        ],
        "hints": [
            "Use `for w in range(weeks):` where `w = 0` represents Week 1.",
            "Inside the loop, add `start + w * step` to `total`.",
            "When `weeks == 0`, `range(0)` executes zero times and returns `0`.",
        ],
    },
    {
        "id": "taxi_tiered_pricing",
        "number": 2,
        "status": "Prototype",
        "domain": "SBL · Piecewise Tiered Pricing",
        "title": "Bridge Task 2: Campus Shuttle / Taxi Tiered Pricing",
        "goal": (
            "Scenario (SBL): Compute the fare in HKD for `km` kilometers (`km >= 0`): "
            "$0 for 0 km, $30 flat rate for the first 2 km (`0 < km <= 2`), plus $8 per extra km above 2 km."
        ),
        "simple_formula": "If km <= 0 -> 0 | If km <= 2 -> 30 | If km > 2 -> 30 + 8 * (km - 2)",
        "formal_latex": r"F(d) = \begin{cases} 0 & d \le 0 \\ 30 & 0 < d \le 2 \\ 30 + 8(d - 2) & d > 2 \end{cases}",
        "example_table": [
            {"Distance": "0 km", "Bracket": "Zero distance", "Fare": "$0"},
            {"Distance": "2 km", "Bracket": "Base 2 km flat rate", "Fare": "$30"},
            {"Distance": "5 km", "Bracket": "$30 + $8 × (5 - 2)", "Fare": "$54"},
        ],
        "watch_out": "Only kilometers beyond 2 km are multiplied by `$8`, not the entire trip distance.",
        "function_name": "tiered_fare",
        "starter_code": """def tiered_fare(km):
    # Stage 1 -> 2 -> 3: Check km <= 0, then km <= 2, then marginal rate above 2 km
    # TODO: Implement piecewise conditions
    pass
""",
        "public_tests": [
            {"input": (2,), "expected": 30},
            {"input": (5,), "expected": 54},
        ],
        "hidden_tests": [
            {"input": (0,), "expected": 0},
            {"input": (10,), "expected": 94},
        ],
        "hints": [
            "Start with `if km <= 0: return 0`.",
            "Next use `elif km <= 2: return 30`.",
            "Finally `return 30 + 8 * (km - 2)`.",
        ],
    },
    {
        "id": "sharing_candies_gcd",
        "number": 3,
        "status": "Prototype",
        "domain": "PBL · Euclidean GCD & Modulo",
        "title": "Bridge Task 3: Sharing Candies Equally (Euclidean GCD)",
        "goal": (
            "Scenario (PBL): You have `a` strawberry candies and `b` lemon candies. Find the largest equal "
            "gift-pack size that divides both `a` and `b` with zero remainder."
        ),
        "simple_formula": "While b != 0: replace (a, b) with (b, a % b)  |  When b == 0, answer is a",
        "formal_latex": r"\gcd(a, b) = \gcd(b, a \bmod b), \quad \text{base case: } \gcd(a, 0) = a",
        "example_table": [
            {"Step": "Start", "a": "12", "b": "8", "Remainder (a % b)": "4"},
            {"Step": "Next", "a": "8", "b": "4", "Remainder (a % b)": "0"},
            {"Step": "Halt", "a": "4", "b": "0", "Remainder (a % b)": "Return 4"},
        ],
        "watch_out": "Use simultaneous assignment `a, b = b, a % b` so `a` is not overwritten before `a % b` runs.",
        "function_name": "share_candies",
        "starter_code": """def share_candies(a, b):
    # Stage 1 -> 2 -> 3: Preserve gcd(a, b) == gcd(b, a % b) until b == 0
    # TODO: Implement while loop and return a
    pass
""",
        "public_tests": [
            {"input": (12, 8), "expected": 4},
            {"input": (7, 5), "expected": 1},
        ],
        "hidden_tests": [
            {"input": (9, 0), "expected": 9},
            {"input": (0, 6), "expected": 6},
        ],
        "hints": [
            "Loop with `while b != 0:`.",
            "Update simultaneously: `a, b = b, a % b`.",
            "After the loop finishes, `return a`.",
        ],
    },
    {
        "id": "simple_probability_counting",
        "number": 4,
        "status": "Prototype",
        "domain": "SBL · Counting Pairs & Probability",
        "title": "Bridge Task 4: Simple Probability & Counting Pairs",
        "goal": (
            "Scenario (SBL): Given a small list of numbered tokens `tokens`, count how many distinct pairs "
            "`(i, j)` with `i < j` have an even sum, and return `even_pairs / total_pairs` rounded to 2 decimals "
            "(return `0.0` if fewer than 2 tokens)."
        ),
        "simple_formula": "If len(tokens) < 2 -> 0.0  |  Otherwise round(even_pairs / total_pairs, 2)",
        "formal_latex": r"P(\text{even sum}) = \frac{|\{(i, j) : 0 \le i < j < n,\ (t_i + t_j) \bmod 2 = 0\}|}{\binom{n}{2}}",
        "example_table": [
            {"Tokens": "[1, 2, 3]", "Distinct Pairs": "(1,2), (1,3), (2,3)", "Probability": "1 / 3 = 0.33"},
            {"Tokens": "[2, 4]", "Distinct Pairs": "(2,4)", "Probability": "1 / 1 = 1.0"},
        ],
        "watch_out": "Guard `len(tokens) < 2` at the top so an empty or 1-item list never divides by zero.",
        "function_name": "even_pair_probability",
        "starter_code": """def even_pair_probability(tokens):
    # Stage 1 -> 2 -> 3: Guard len(tokens) < 2, then count pairs with i < j
    if len(tokens) < 2:
        return 0.0
    # TODO: Count total_pairs and even_pairs
    pass
""",
        "public_tests": [
            {"input": ([1, 2, 3],), "expected": 0.33},
            {"input": ([2, 4],), "expected": 1.0},
        ],
        "hidden_tests": [
            {"input": ([5],), "expected": 0.0},
            {"input": ([],), "expected": 0.0},
        ],
        "hints": [
            "Use `for i in range(len(tokens)):` and `for j in range(i + 1, len(tokens)):`.",
            "Check `(tokens[i] + tokens[j]) % 2 == 0` to detect an even sum.",
            "Return `round(even_pairs / total_pairs, 2)`.",
        ],
    },
    {
        "id": "logic_truth_counterexamples",
        "number": 5,
        "status": "Prototype",
        "domain": "PBL · Logic Truth & Counterexamples",
        "title": "Bridge Task 5: Logic Truth & Edge-Case Counterexamples",
        "goal": (
            "Scenario (PBL): Audit a grading rule on `scores`: 'If the list is non-empty (`P`), then the "
            "average score must be at least 50 (`Q`).' Return `True` if satisfied, or `False` if `scores` is a counterexample."
        ),
        "simple_formula": "If len(scores) == 0 -> True (vacuous truth)  |  Else sum(scores) / len(scores) >= 50",
        "formal_latex": r"\Phi(S) \equiv (|S| > 0) \implies \left(\frac{1}{|S|}\sum_{x \in S} x \ge 50\right)",
        "example_table": [
            {"Scores": "[] (Empty)", "Logic Evaluation": "Premise false -> vacuously True", "Output": "True"},
            {"Scores": "[60, 40]", "Logic Evaluation": "Average 50.0 >= 50", "Output": "True"},
            {"Scores": "[30, 40]", "Logic Evaluation": "Average 35.0 < 50 (Counterexample)", "Output": "False"},
        ],
        "watch_out": "An empty list `[]` must return `True` without triggering a `ZeroDivisionError`.",
        "function_name": "audit_score_rule",
        "starter_code": """def audit_score_rule(scores):
    # Stage 1 -> 2 -> 3: Empty list is vacuously True; otherwise check average >= 50
    # TODO: Implement empty guard and average threshold check
    pass
""",
        "public_tests": [
            {"input": ([60, 40],), "expected": True},
            {"input": ([30, 40],), "expected": False},
        ],
        "hidden_tests": [
            {"input": ([],), "expected": True},
            {"input": ([50],), "expected": True},
        ],
        "hints": [
            "Check `if len(scores) == 0: return True` first.",
            "Compute `avg = sum(scores) / len(scores)`.",
            "Return `avg >= 50`.",
        ],
    },
]

PROMPT_LIBRARY = [
    {
        "tool": "ChatGPT (5.4) · Logic Mode",
        "label": "Invariant & Decomposition Scaffold",
        "prompt": (
            "I completed my 15-minute solo Think phase under our SRL Contract. Do NOT write full Python code. "
            "Check whether my mathematical invariant and boundary cases cover zero and empty inputs."
        ),
    },
    {
        "tool": "Gemini (3.1 Pro) · Debug Mode",
        "label": "Trace & Syntax Halting-Point Helper",
        "prompt": (
            "My Python function fails on a boundary case. Walk me through a variable trace for one small example "
            "and ask one guiding question so I can resolve this Production Halting Point myself."
        ),
    },
    {
        "tool": "Auditor · Third-Eye Mode",
        "label": "Counterexample & Hallucination Audit",
        "prompt": (
            "Act as an Auditor in our Trio Partnership. Suggest one adversarial boundary input (such as 0, 1, or []) "
            "that could break a naive solution, without revealing the implementation."
        ),
    },
]

EVALUATION_RUBRIC = [
    {
        "criterion": "1. Mathematical Logic Alignment",
        "prototype": "Everyday and formal invariants are articulated before coding.",
        "self_check": "Can I state the mathematical rule and boundary cases in plain English?",
    },
    {
        "criterion": "2. Algorithmic Decomposition",
        "prototype": "Steps separate input guards, loop/branch updates, and return values.",
        "self_check": "Does each Python block correspond to one decomposed step?",
    },
    {
        "criterion": "3. Python Implementation & Edge Cases",
        "prototype": "Passes public examples and hidden boundary counterexamples in RAM.",
        "self_check": "Did I verify zero, single-element, and vacuous-truth inputs?",
    },
    {
        "criterion": "4. GenAI Reflection & Academic Integrity",
        "prototype": "Socratic AI clues are audited; zero unmarked AI code is submitted.",
        "self_check": "Can I explain every line independently under the SRL Contract?",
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
            errors.append(f"{type(node).__name__} is not needed for these bridge tasks.")
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in BLOCKED_NAMES:
                errors.append(f"Calling `{node.func.id}` is blocked for safety.")
        if isinstance(node, ast.Name):
            if node.id in BLOCKED_NAMES or (node.id.startswith("__") and node.id.endswith("__")):
                errors.append(f"Identifier `{node.id}` is blocked for safety.")
    return list(dict.fromkeys(errors))


def check_result_match(result: Any, expected: Any) -> Tuple[bool, str]:
    if result is None:
        return False, "Function returned `None` (remember to include a `return` statement)."
    if isinstance(expected, bool) and not isinstance(result, bool):
        return False, f"Expected boolean (`True` or `False`), got `{type(result).__name__}`."
    if isinstance(expected, int) and not isinstance(expected, bool) and isinstance(result, float):
        return False, "Expected an exact integer (`int`), got a decimal (`float`)."
    if isinstance(expected, float) and isinstance(result, (int, float)):
        return abs(float(result) - expected) < 1e-4, ""
    return (result == expected), ""


def evaluate_task_in_ram(code: str, task: Dict[str, Any]) -> Dict[str, Any]:
    """Run student code strictly in volatile RAM without writing files or logs."""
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
            "message": f"SyntaxError on line {exc.lineno}: {exc.msg}",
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
            "message": f"Runtime error: {exc}",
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
            note = "Division by zero on a boundary input."
        except Exception as exc:
            actual = f"Error: {exc}"
            ok = False

        if ok:
            passed += 1
        elif not first_note and note:
            first_note = note

        details.append(
            {
                "Case": "Example" if t["public"] else "Boundary Edge Case",
                "Input": str(args),
                "Expected": str(expected),
                "Your Output": str(actual),
                "Status": "Pass" if ok else "Fail",
                "ok": ok,
                "public": t["public"],
            }
        )

    success = passed == total_tests
    if success:
        msg = "Prototype Output Verified in RAM: all public examples and boundary edge cases passed."
        level = "correct"
    else:
        failed_pub = [d for d in details if d["public"] and not d["ok"]]
        if failed_pub:
            f = failed_pub[0]
            msg = f"Production Halting Point on input {f['Input']}: expected {f['Expected']}, got {f['Your Output']}."
        else:
            msg = "Public examples passed, but a hidden boundary edge case failed."
        if first_note:
            msg = f"{msg} Clue: {first_note}"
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
# SOCRATIC ORANGE CAT AI AGENT (SESSION-ONLY PLACEHOLDER)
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
        "sequential_overwrite": False,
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
    Provides ZPD-aligned guiding clues without dumping complete answers.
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

    if re.search(
        r"(give|write|show|solve|do).*(full|entire|whole|complete|exact|answer|solution|code)",
        ql,
    ):
        return (
            f"🐱 **Socratic Cognitive Scaffold ({mode}):** Under our SRL Contract, I will not dump full code—"
            "building the Cognitive Bridge yourself prevents passive copying.\n\n"
            f"- **ZPD Clue:** {task['hints'][0]}\n"
            f"- **Question for {role}:** What should `{task['function_name']}` return on `{task['hidden_tests'][0]['input']}`?"
        )

    if "audit" in ql or mode == "Auditor Mode":
        edge_in = task["hidden_tests"][0]["input"]
        return (
            f"🐱 **Auditor Mode · Third-Eye Review:**\n"
            f"- Trace `{task['function_name']}{edge_in}` by hand before trusting any AI output.\n"
            f"- **Boundary Pitfall:** {task['watch_out']}\n"
            "- Confirm that you can explain every line without external assistance."
        )

    if "pseudocode" in ql or "translate" in ql:
        return (
            f"🐱 **Algorithmic Decomposition Clue ({mode}):**\n"
            "1. **Guard:** Handle boundary inputs (`0`, `1`, or `[]`) at the top.\n"
            "2. **Core Logic:** Translate the one-line math rule into a loop or conditional.\n"
            "3. **Return:** Output the exact expected Python type.\n\n"
            "Which of those three stages would you like to verify next?"
        )

    if "edge" in ql or "check" in ql:
        edge_in = task["hidden_tests"][0]["input"]
        return (
            f"🐱 **Boundary Counterexample Check ({mode}):**\n"
            f"Trace `{task['function_name']}{edge_in}` line by line. Does your current condition handle "
            "that boundary before performing division or loop accumulation?"
        )

    if diag["syntax_error"]:
        return (
            f"🐱 **Gemini (3.1 Pro) Debug Clue:** Python reported a syntax issue at `{diag['syntax_error']}`. "
            "Check colons (`:`), matching parentheses, and 4-space indentation."
        )

    if diag["has_print"] and not diag["has_return"]:
        return (
            "🐱 **Gemini (3.1 Pro) Debug Clue:** `print(...)` writes text to the console, "
            "whereas the sandbox verifier requires `return ...` to inspect your function's value."
        )

    if task["id"] == "sharing_candies_gcd" and diag["sequential_overwrite"]:
        return (
            "🐱 **Gemini (3.1 Pro) Debug Clue:** Assigning `a = b` before `b = a % b` erases the original `a`. "
            "Use simultaneous tuple unpacking: `a, b = b, a % b`."
        )

    if "stuck" in ql or "hint" in ql:
        return (
            f"🐱 **ZPD Hint ({mode}):**\n"
            f"- {task['hints'][0]}\n"
            f"- Try tracing `{task['public_tests'][0]['input']}` step by step first."
        )

    if feedback and not feedback.get("ok"):
        return (
            f"🐱 **Halting-Point Clue ({mode}):** {feedback['message']}\n\n"
            "Compare your code against the Example table on the left to spot where the logic diverges."
        )

    return (
        f"🐱 **Cat Tutor ({mode} · {role}):**\n"
        f"Ready to scaffold **{task['title']}**. Share your decomposed plan or select a quick prompt above."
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
            "invariant_holds": False,
            "boundary_tested": False,
            "no_blind_copy": False,
            "third_eye_done": False,
        },
        "reflect_q1": "",
        "reflect_q2": "",
        "reflect_q3": "",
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
        "invariant_holds": False,
        "boundary_tested": False,
        "no_blind_copy": False,
        "third_eye_done": False,
    }
    st.session_state.reflect_q1 = ""
    st.session_state.reflect_q2 = ""
    st.session_state.reflect_q3 = ""


# =========================================================
# GLOBAL THEME, BUBBLE EXPANDERS & HOVER MICRO-INTERACTIONS CSS
# =========================================================
def inject_global_styles() -> None:
    st.markdown(
        """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        .stApp {
            background: radial-gradient(circle at 20% 10%, #162038 0%, #0D1426 55%, #090E1A 100%);
            color: #E2E8F0;
        }
        /* Sufficient top padding in normal flow so top ethics banner is never clipped */
        .block-container {
            padding-top: 3.6rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1380px !important;
        }

        /* Fully Visible Top Ethics & Zero-Data Status Bar */
        .top-ethics-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            padding: 0.7rem 1.2rem;
            border-radius: 999px;
            background: rgba(16, 185, 129, 0.15);
            border: 1px solid rgba(52, 211, 153, 0.5);
            color: #A7F3D0;
            font-size: 0.82rem;
            font-weight: 700;
            margin-bottom: 1.15rem;
        }
        .top-ethics-pill {
            padding: 0.18rem 0.65rem;
            border-radius: 999px;
            background: rgba(6, 78, 59, 0.88);
            border: 1px solid rgba(52, 211, 153, 0.6);
            color: #6EE7B7;
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        /* Hero Bubble & Typography Hierarchy */
        .hero-bubble {
            padding: 1.65rem 1.9rem;
            border-radius: 24px;
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.84) 0%, rgba(15, 23, 42, 0.92) 100%);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(99, 102, 241, 0.36);
            box-shadow: 0 14px 36px rgba(2, 6, 23, 0.48);
            margin-bottom: 1.1rem;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .hero-bubble:hover {
            transform: translateY(-3px) scale(1.01);
            border-color: rgba(56, 189, 248, 0.55);
            box-shadow: 0 18px 40px rgba(56, 189, 248, 0.15);
        }
        .small-badge {
            display: inline-block;
            padding: 0.2rem 0.7rem;
            border-radius: 999px;
            background: rgba(56, 189, 248, 0.16);
            border: 1px solid rgba(56, 189, 248, 0.42);
            color: #7DD3FC;
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            margin-bottom: 0.45rem;
        }
        .prototype-tag {
            display: inline-block;
            padding: 0.14rem 0.55rem;
            border-radius: 999px;
            background: rgba(167, 139, 250, 0.18);
            border: 1px solid rgba(167, 139, 250, 0.45);
            color: #DDD6FE;
            font-size: 0.7rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-left: 0.4rem;
            vertical-align: middle;
        }
        .brand-gradient-title {
            font-size: clamp(2.4rem, 3.8vw, 3rem);
            font-weight: 900;
            line-height: 1.12;
            margin: 0 0 0.45rem 0;
            background: linear-gradient(90deg, #F8FAFC 0%, #38BDF8 50%, #A78BFA 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.02em;
        }
        .hero-one-liner {
            font-size: 1.04rem;
            color: #CBD5E1;
            margin: 0;
            line-height: 1.55;
        }

        /* Soft Bubble Cards & Expandable Bubbles with Hover Lift */
        .soft-bubble {
            padding: 1.05rem 1.25rem;
            border-radius: 20px;
            background: rgba(30, 41, 59, 0.64);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(148, 163, 184, 0.24);
            box-shadow: 0 8px 22px rgba(2, 6, 23, 0.32);
            margin-bottom: 0.85rem;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .soft-bubble:hover {
            transform: translateY(-3px) scale(1.02);
            border-color: rgba(56, 189, 248, 0.55);
            box-shadow: 0 12px 28px rgba(56, 189, 248, 0.16);
        }

        div[data-testid="stExpander"] {
            border-radius: 20px !important;
            background: rgba(30, 41, 59, 0.66) !important;
            border: 1px solid rgba(148, 163, 184, 0.26) !important;
            box-shadow: 0 8px 20px rgba(2, 6, 23, 0.28) !important;
            margin-bottom: 0.75rem !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
        }
        div[data-testid="stExpander"]:hover {
            transform: translateY(-3px) scale(1.02) !important;
            border-color: rgba(56, 189, 248, 0.6) !important;
            box-shadow: 0 12px 26px rgba(56, 189, 248, 0.16) !important;
        }
        div[data-testid="stExpander"] summary {
            font-size: 1rem !important;
            font-weight: 700 !important;
            color: #F8FAFC !important;
            padding: 0.45rem 0.6rem !important;
        }

        /* Unified Pill Buttons & Dominant Primary CTA */
        .stButton > button {
            border-radius: 14px !important;
            font-weight: 700 !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
        }
        .stButton > button:hover {
            transform: translateY(-3px) scale(1.04) !important;
            box-shadow: 0 10px 24px rgba(56, 189, 248, 0.26) !important;
            border-color: #38BDF8 !important;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #2563EB 0%, #4F46E5 100%) !important;
            border: 1px solid #60A5FA !important;
            color: #FFFFFF !important;
        }

        /* Workspace Column Headers & VS Code Chrome */
        .pane-pill-header {
            padding: 0.48rem 0.9rem;
            border-radius: 999px;
            background: rgba(30, 41, 59, 0.86);
            border: 1px solid rgba(56, 189, 248, 0.36);
            color: #E0F2FE;
            font-size: 0.8rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.75rem;
            text-align: center;
        }
        .vscode-top-strip {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.48rem 0.95rem;
            border-radius: 14px 14px 0 0;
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
            font-size: 0.9rem !important;
            line-height: 1.5 !important;
            background-color: #0F172A !important;
            color: #F1F5F9 !important;
            border: 1px solid #334155 !important;
            border-radius: 0 0 14px 14px !important;
        }

        /* Friendly Feedback Bubbles */
        .feedback-ok {
            padding: 0.75rem 1rem;
            border-radius: 16px;
            background: rgba(6, 78, 59, 0.48);
            border: 1px solid #10B981;
            color: #ECFDF5;
            font-size: 0.9rem;
            margin-bottom: 0.65rem;
        }
        .feedback-warn {
            padding: 0.75rem 1rem;
            border-radius: 16px;
            background: rgba(120, 53, 15, 0.48);
            border: 1px solid #F59E0B;
            color: #FEF3C7;
            font-size: 0.9rem;
            margin-bottom: 0.65rem;
        }
        .feedback-err {
            padding: 0.75rem 1rem;
            border-radius: 16px;
            background: rgba(127, 29, 29, 0.48);
            border: 1px solid #EF4444;
            color: #FEE2E2;
            font-size: 0.9rem;
            margin-bottom: 0.65rem;
        }

        /* Dedicated Standing Orange Cat AI Panel */
        .cat-agent-card {
            padding: 1.1rem;
            border-radius: 22px;
            background: linear-gradient(160deg, rgba(30, 41, 59, 0.88) 0%, rgba(15, 23, 42, 0.94) 100%);
            border: 1px solid rgba(251, 146, 60, 0.45);
            box-shadow: 0 12px 28px rgba(2, 6, 23, 0.45);
            text-align: center;
            margin-bottom: 0.75rem;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .cat-agent-card:hover {
            transform: translateY(-3px) scale(1.02);
            border-color: #FB923C;
            box-shadow: 0 14px 32px rgba(251, 146, 60, 0.2);
        }
        .cat-img-frame {
            display: inline-block;
            padding: 8px;
            border-radius: 20px;
            background: rgba(255, 251, 245, 0.95);
            border: 1.5px solid rgba(251, 146, 60, 0.65);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.3);
            animation: catIdleFloat 2.8s ease-in-out infinite alternate;
            margin-bottom: 0.55rem;
        }
        @keyframes catIdleFloat {
            0% { transform: translateY(0px) scale(1); }
            100% { transform: translateY(-5px) scale(1.02); }
        }
        .cat-stand-photo {
            width: 112px;
            height: auto;
            display: block;
            border-radius: 14px;
        }
        .cat-fallback-badge {
            width: 104px;
            height: 104px;
            border-radius: 16px;
            background: linear-gradient(135deg, #F97316, #EA580C);
            color: #FFF7ED;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 1.8rem;
        }
        .cat-status-chip {
            display: inline-block;
            padding: 0.2rem 0.7rem;
            border-radius: 999px;
            background: rgba(251, 146, 60, 0.18);
            border: 1px solid rgba(251, 146, 60, 0.5);
            color: #FDBA74;
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.35rem;
        }
        .cat-privacy-caption {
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
# TOP ETHICS STATUS BAR & CLEAN STAGE NAVIGATION
# =========================================================
def render_top_shell() -> None:
    st.markdown(
        f"""
        <div class='top-ethics-bar'>
            <span>🛡️ {ETHICS_BANNER_TEXT}</span>
            <span class='top-ethics-pill'>RSLEIHE 2026–27 · Session State Only</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav1, nav2, nav3, nav4 = st.columns([1.35, 1.35, 1.35, 0.75], gap="small")
    with nav1:
        if st.button("🏠 Stage 1 · Home", type="secondary", use_container_width=True):
            st.session_state.active_stage = STAGES[0]
            st.rerun()
    with nav2:
        if st.button("💻 Stage 2 · Workspace", type="secondary", use_container_width=True):
            st.session_state.active_stage = STAGES[1]
            st.rerun()
    with nav3:
        if st.button("🔍 Stage 3 · Audit & Reflect", type="secondary", use_container_width=True):
            st.session_state.active_stage = STAGES[2]
            st.rerun()
    with nav4:
        if st.button("↺ Reset", help="Clear all volatile RAM state", use_container_width=True):
            clear_ram_session()
            st.rerun()

    st.caption(
        f"View: **{st.session_state.active_stage}** · "
        f"Trio Role: **{st.session_state.active_role}** · "
        f"Prototype Tasks Verified in RAM: **{len(st.session_state.completed_tasks)}/{len(PROTOTYPE_TASKS)}**"
    )


# =========================================================
# STAGE 1: HOME & CLICKABLE BUBBLES (OBVIOUS NEXT ACTION)
# =========================================================
def render_stage_one_home() -> None:
    st.markdown(
        f"""
        <div class='hero-bubble'>
            <span class='small-badge'>{PROJECT_FULL_TITLE}</span>
            <h1 class='brand-gradient-title'>Logic Bridge Lab</h1>
            <p class='hero-one-liner'>
                A Cognitive Bridge for the GenAI-Enabled Math-to-Programming Transition—closing the
                Logic-Syntax Gap through Think–Pair–GenAI, Role Rotation, and Socratic scaffolding.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Single dominant primary CTA
    if st.button("Start Bridge Task 1 →", type="primary", use_container_width=True):
        if st.session_state.think_timer_start is None:
            st.session_state.think_timer_start = time.time()
        st.session_state.selected_task_id = PROTOTYPE_TASKS[0]["id"]
        st.session_state.active_stage = STAGES[1]
        st.rerun()

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Compact clickable bubbles (collapsed by default)
    with st.expander(f"🧭 Trio Role Selector (Current: {st.session_state.active_role})", expanded=False):
        chosen_role = st.radio(
            "Select your active role in the Trio Partnership:",
            options=list(TRIO_ROLES.keys()),
            index=list(TRIO_ROLES.keys()).index(st.session_state.active_role),
            horizontal=True,
        )
        if chosen_role != st.session_state.active_role:
            st.session_state.active_role = chosen_role
            st.rerun()
        role_data = TRIO_ROLES[st.session_state.active_role]
        st.write(f"**{st.session_state.active_role}:** {role_data['detail']}")
        st.caption(f"Third-Eye Responsibility: {role_data['third_eye']}")

    with st.expander("📜 SRL Contract (15-Min Solo Think + 20% Penalty Notice)", expanded=False):
        st.write(
            "Under the Self-Regulated Learning (SRL) Contract, commit to 15 minutes of solo work before "
            "requesting AI assistance. Submitting unmarked AI-generated code incurs a 20% penalty."
        )
        st.session_state.srl_solo_goal = st.text_input(
            "My 15-minute solo math hypothesis (RAM-only):",
            value=st.session_state.srl_solo_goal,
            placeholder="e.g., Write down the loop invariant and boundary cases before consulting the Cat Agent.",
        )
        st.session_state.srl_contract_signed = st.checkbox(
            "I accept the 15-minute solo Think rule and the 20% penalty notice for unmarked AI code.",
            value=st.session_state.srl_contract_signed,
        )
        t_c1, t_c2 = st.columns([1.0, 1.4])
        with t_c1:
            if st.button("⏱️ Start / Restart 15-Min Timer", use_container_width=True):
                st.session_state.think_timer_start = time.time()
                st.rerun()
        with t_c2:
            if st.session_state.think_timer_start is not None:
                elapsed = int(time.time() - st.session_state.think_timer_start)
                rem = max(0, 15 * 60 - elapsed)
                mins, secs = divmod(rem, 60)
                st.caption(f"Solo Think timer active in RAM: **{mins:02d}:{secs:02d}** remaining.")
            else:
                st.caption("Optional 15-minute solo pacing timer (volatile RAM only).")

    with st.expander("🐱 Meet the Orange Cat AI Agent (Session-only)", expanded=False):
        st.write(
            "Anchored in the right panel of Stage 2, the standing Orange Cat acts as a Socratic Cognitive "
            "Scaffold within your Zone of Proximal Development (ZPD). Switch between ChatGPT (5.4) Logic Mode, "
            "Gemini (3.1 Pro) Debug Mode, and Auditor Mode. Conversations remain strictly session-only in RAM."
        )

    with st.expander("🎓 Pilot Context & Teacher Guidance (MIT Python Intro, Sep–Dec 2026)", expanded=False):
        st.write(
            "Developed for introductory Python courses at MIT within an AI and Educational Technology context "
            "(Phase 1 toolkit preparation: Mar–Aug 2026; execution phase: Sep–Dec 2026). Teachers serve as "
            "Learning Designers and Ethical Mentors—curating curriculum-compliant Scenario-Based Learning (SBL) "
            "and Project-Based Learning (PBL) materials, defining academic integrity and AI boundaries, guiding "
            "student co-design, mentoring pedagogical design, and ensuring toolkit quality. Because no institutional "
            "ethics approval covers data collection, zero participant data or counts are collected."
        )

    with st.expander("🧩 Trio Partnership & Three Gaps", expanded=False):
        st.write(
            "The Trio Partnership Logic Bridge unites three actors: (1) Students as Active Co-creators keeping "
            "learning logs, manually refining code, and auditing AI output; (2) Teachers as Learning Designers & "
            "Ethical Mentors; and (3) GenAI Tools as Socratic Cognitive Scaffolds rather than replacements for thought. "
            "Together, this structure addresses the teaching–learning gap (bridging abstract proofs to syntax), "
            "the pedagogical–technology gap (keeping AI Socratic), and the learning–technology gap (preventing "
            "Production Halting Points and decreased self-efficacy)."
        )

    with st.expander("🧪 Prototype vs Validated Status & Sustainability", expanded=False):
        st.write(
            "This workspace demonstrates 5 introductory tasks from our broader Prototype roadmap of 20 GenAI-powered "
            "bridge tasks and 50 prompt templates. Prototype Outputs (exploratory code and Socratic dialogues in RAM) "
            "are explicitly distinguished from Validated Outputs (solutions verified against boundary tests and "
            "curriculum rubrics), and not all roadmap items are validated yet. Any projected learning gains are "
            "treated as ambitious targets to be validated with clear instruments rather than claimed as achieved "
            "results. Structurally, departmental teaching teams maintain the Trio materials, open/institutional API "
            "quotas cover lightweight Socratic usage, and findings are shared via faculty workshops."
        )


# =========================================================
# STAGE 2: 3-COLUMN BRIDGE WORKSPACE & STANDING CAT AGENT
# =========================================================
def render_orange_cat_panel(task: Dict[str, Any]) -> None:
    st.markdown("<div class='pane-pill-header'>🐱 Orange Cat AI Agent</div>", unsafe_allow_html=True)

    cat_uri = _load_asset_image_base64("assets/cat_stand.jpg")
    if cat_uri:
        cat_visual = f"<img src='{cat_uri}' alt='Standing Orange Cat AI Agent' class='cat-stand-photo' />"
    else:
        cat_visual = "<div class='cat-fallback-badge'>🐱<span style='font-size:0.7rem;'>CAT AGENT</span></div>"

    is_open = st.session_state.cat_agent_open
    status_label = f"AI Agent · {st.session_state.agent_mode}" if is_open else "AI Agent · Standing By"

    st.markdown(
        f"""
        <div class='cat-agent-card'>
            <div class='cat-img-frame'>{cat_visual}</div><br>
            <span class='cat-status-chip'>{status_label}</span>
            <div style='font-size:0.88rem; color:#F1F5F9; font-weight:700; margin-top:0.2rem;'>
                Socratic Cognitive Scaffold (ZPD)
            </div>
            <div class='cat-privacy-caption'>
                Agent conversation is session-only and never saved or transmitted.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not is_open:
        if st.button("🐱 Open AI Agent / Talk to the Cat Agent", type="primary", use_container_width=True):
            st.session_state.cat_agent_open = True
            st.rerun()
        return

    if st.button("Collapse to Standing Idle", use_container_width=True):
        st.session_state.cat_agent_open = False
        st.rerun()

    selected_mode = st.selectbox(
        "Scaffold Mode",
        options=["ChatGPT Logic Mode", "Gemini Debug Mode", "Auditor Mode"],
        index=["ChatGPT Logic Mode", "Gemini Debug Mode", "Auditor Mode"].index(st.session_state.agent_mode),
        key="cat_agent_mode_select",
    )
    if selected_mode != st.session_state.agent_mode:
        st.session_state.agent_mode = selected_mode
        st.rerun()

    quick_buttons = [
        "I'm stuck",
        "Give a hint, not the answer",
        "Check edge cases",
        "Translate idea to pseudocode",
        "Audit this AI claim",
    ]
    for idx, label in enumerate(quick_buttons):
        if st.button(label, key=f"cat_quick_{task['id']}_{idx}", use_container_width=True):
            reply = agent_reply(label)
            st.session_state.agent_chat.append({"role": "user", "content": label})
            st.session_state.agent_chat.append({"role": "assistant", "content": reply})
            st.rerun()

    chat_box = st.container(height=240)
    with chat_box:
        if not st.session_state.agent_chat:
            with st.chat_message("assistant"):
                st.markdown(
                    f"Standing by in **{st.session_state.agent_mode}**. Ask for a Socratic clue on "
                    f"`{task['function_name']}`—I scaffold your thinking without dumping full code."
                )
        for msg in st.session_state.agent_chat[-10:]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    prompt_in = st.chat_input("Ask the Cat Agent for a guiding clue...", key=f"cat_input_{task['id']}")
    if prompt_in and prompt_in.strip():
        clean_q = prompt_in.strip()
        reply = agent_reply(clean_q)
        st.session_state.agent_chat.append({"role": "user", "content": clean_q})
        st.session_state.agent_chat.append({"role": "assistant", "content": reply})
        st.rerun()


def render_stage_two_workspace() -> None:
    top_task_col, top_role_col = st.columns([2.2, 1.0], gap="medium")
    with top_task_col:
        task_ids = [t["id"] for t in PROTOTYPE_TASKS]
        chosen_tid = st.selectbox(
            "Select Prototype Bridge Task",
            options=task_ids,
            index=task_ids.index(st.session_state.selected_task_id),
            format_func=lambda tid: (
                f"{'✅ ' if tid in st.session_state.completed_tasks else '🎯 '}"
                f"{get_task_by_id(tid)['title']}  [{get_task_by_id(tid)['status']}]"
            ),
            label_visibility="collapsed",
        )
        if chosen_tid != st.session_state.selected_task_id:
            st.session_state.selected_task_id = chosen_tid
            st.rerun()

    with top_role_col:
        role_val = st.selectbox(
            "Active Trio Role",
            options=list(TRIO_ROLES.keys()),
            index=list(TRIO_ROLES.keys()).index(st.session_state.active_role),
            label_visibility="collapsed",
        )
        if role_val != st.session_state.active_role:
            st.session_state.active_role = role_val
            st.rerun()

    task = get_task_by_id(st.session_state.selected_task_id)
    feedback = st.session_state.task_feedback.get(task["id"])

    # 3-Column Layout: Left Task & Math Logic | Center Python Sandbox | Right Cat AI Agent
    left_col, center_col, right_col = st.columns([1.25, 1.55, 1.0], gap="medium")

    # LEFT COLUMN: BEGINNER-FRIENDLY TASK & MATH LOGIC
    with left_col:
        st.markdown("<div class='pane-pill-header'>🎯 Task &amp; Math Logic</div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class='soft-bubble'>
                <span class='small-badge'>{task['domain']}</span>
                <span class='prototype-tag'>{task['status']}</span>
                <h4 style='margin:0.3rem 0 0.45rem 0; color:#F8FAFC;'>{task['title']}</h4>
                <p style='color:#E2E8F0; font-size:0.92rem; line-height:1.5; margin:0;'>
                    <b>Your goal:</b> {task['goal']}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("**Simple Rule & Pseudocode Clue**")
        st.code(task["simple_formula"], language="text")

        st.markdown("**Small Concrete Example**")
        st.table(task["example_table"])

        st.markdown(
            f"""
            <div class='soft-bubble' style='border-left: 4px solid #F59E0B;'>
                <b>⚠️ Watch out for:</b> {task['watch_out']}
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("📐 Formal Mathematical Specification", expanded=False):
            st.latex(task["formal_latex"])
            st.caption("Four Bridge Stages: Mathematical Logic → Algorithmic Decomposition → Python Implementation → GenAI Reflection.")

    # CENTER COLUMN: VS CODE-STYLE PYTHON SANDBOX
    with center_col:
        st.markdown("<div class='pane-pill-header'>💻 Python Sandbox (RAM Only)</div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class='vscode-top-strip'>
                <div>
                    <span class='vscode-dots'>
                        <span class='vscode-dot' style='background:#EF4444;'></span>
                        <span class='vscode-dot' style='background:#F59E0B;'></span>
                        <span class='vscode-dot' style='background:#10B981;'></span>
                    </span>
                    <code>{task['function_name']}.py</code>
                </div>
                <span>Prototype · RAM-Only</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        user_code = st.text_area(
            "Python Sandbox Editor",
            value=st.session_state.code_buffers[task["id"]],
            height=265,
            key=f"editor_{task['id']}",
            label_visibility="collapsed",
        )
        st.session_state.code_buffers[task["id"]] = user_code

        b1, b2, b3 = st.columns([1.3, 1.0, 1.0], gap="small")
        with b1:
            if st.button("▶ Run Code", type="primary", use_container_width=True, key=f"run_{task['id']}"):
                res = evaluate_task_in_ram(user_code, task)
                st.session_state.task_feedback[task["id"]] = res
                if res["ok"] and task["id"] not in st.session_state.completed_tasks:
                    st.session_state.completed_tasks.append(task["id"])
                st.rerun()
        with b2:
            if st.button("💡 Next Hint", use_container_width=True, key=f"hint_btn_{task['id']}"):
                cur = st.session_state.hint_levels.get(task["id"], 0)
                if cur < len(task["hints"]):
                    st.session_state.hint_levels[task["id"]] = cur + 1
                st.rerun()
        with b3:
            if st.button("↺ Reset", use_container_width=True, key=f"reset_btn_{task['id']}"):
                st.session_state.code_buffers[task["id"]] = task["starter_code"]
                st.session_state.hint_levels[task["id"]] = 0
                st.session_state.task_feedback.pop(task["id"], None)
                st.rerun()

        unlocked = st.session_state.hint_levels.get(task["id"], 0)
        for i in range(unlocked):
            st.info(f"**Hint {i + 1}:** {task['hints'][i]}")

        st.markdown("**RAM Output Terminal**")
        if not feedback:
            st.caption("Click **▶ Run Code** to verify your solution on examples and boundary counterexamples in RAM.")
        else:
            lvl = feedback.get("level", "partial")
            if lvl == "correct":
                st.markdown(
                    f"<div class='feedback-ok'><b>Passed ({feedback['passed']}/{feedback['total']}):</b> {feedback['message']}</div>",
                    unsafe_allow_html=True,
                )
            elif lvl == "error":
                st.markdown(
                    f"<div class='feedback-err'><b>Halting Point:</b> {feedback['message']}</div>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"<div class='feedback-warn'><b>Keep Iterating ({feedback['passed']}/{feedback['total']}):</b> {feedback['message']}</div>",
                    unsafe_allow_html=True,
                )

            details = feedback.get("details", [])
            if details:
                clean_rows = [
                    {
                        "Scope": d["Case"],
                        "Input": d["Input"],
                        "Expected": d["Expected"],
                        "Your Output": d["Your Output"],
                        "Result": "✅ Pass" if d["ok"] else "❌ Fail",
                    }
                    for d in details
                ]
                st.table(clean_rows)

    # RIGHT COLUMN: DEDICATED STANDING ORANGE CAT AI AGENT PANEL
    with right_col:
        render_orange_cat_panel(task)


# =========================================================
# STAGE 3: SIMPLIFIED TO 3 CLICKABLE BUBBLES
# =========================================================
def render_stage_three_audit_and_reflection() -> None:
    st.markdown(
        """
        <div class='soft-bubble'>
            <span class='small-badge'>Stage 3 · Audit, Reflection &amp; Toolkit</span>
            <h3 style='margin:0.2rem 0 0.3rem 0; color:#F8FAFC;'>Third-Eye Audit &amp; Volatile SRL Reflection</h3>
            <p style='color:#CBD5E1; font-size:0.94rem; margin:0;'>
                Complete your local self-audit and reflection below. All entries exist solely in browser RAM
                and disappear when this session ends.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Bubble 1: Quick Self-Audit
    with st.expander("🔍 Quick Self-Audit", expanded=True):
        checks = st.session_state.audit_checks
        checks["invariant_holds"] = st.checkbox(
            "The mathematical invariant holds across every step of my code.",
            value=checks["invariant_holds"],
        )
        checks["boundary_tested"] = st.checkbox(
            "Boundary, zero, and edge inputs were tested independently.",
            value=checks["boundary_tested"],
        )
        checks["no_blind_copy"] = st.checkbox(
            "No unmarked AI code was blindly copied (SRL Contract respected).",
            value=checks["no_blind_copy"],
        )
        checks["third_eye_done"] = st.checkbox(
            "Auditor / Third-Eye review completed on logic and AI claims.",
            value=checks["third_eye_done"],
        )
        done_cnt = sum(1 for v in checks.values() if v)
        st.caption(f"Local Self-Audit Checklist: **{done_cnt}/4** verified in RAM.")

    # Bubble 2: My Reflection (RAM-only, not saved)
    with st.expander("📝 My Reflection (RAM-only, not saved)", expanded=True):
        st.session_state.reflect_q1 = st.text_input(
            "1. Where did you feel the Logic-Syntax Gap most clearly?",
            value=st.session_state.reflect_q1,
            placeholder="e.g., Translating the weekly deposit step into a zero-indexed Python loop.",
        )
        st.session_state.reflect_q2 = st.text_input(
            "2. How did the Orange Cat AI Agent scaffold your reasoning without giving the answer?",
            value=st.session_state.reflect_q2,
            placeholder="e.g., Gemini Debug Mode asked me to trace the boundary case km = 0.",
        )
        st.session_state.reflect_q3 = st.text_input(
            "3. What counterexample or edge case did your Auditor check catch?",
            value=st.session_state.reflect_q3,
            placeholder="e.g., Empty score list [] returning True under vacuous truth.",
        )
        st.caption("Session-only scratchpad: never stored, exported, or uploaded.")

    # Bubble 3: Guides, Templates, Rubric & Reflections (Collapsed by default)
    with st.expander("📚 Guides, Templates, Rubric & Reflections", expanded=False):
        st.markdown("#### Prompt Templates Library (Prototype Roadmap: 50 Templates Scope)")
        for item in PROMPT_LIBRARY:
            st.markdown(f"- **{item['tool']} — {item['label']}:** `{item['prompt']}`")

        st.markdown("#### 4-Stage Knowledge Guide")
        for stage_title, stage_desc in FOUR_TASK_STAGES:
            st.markdown(f"- **{stage_title}:** {stage_desc}")

        st.markdown("#### Local Self-Check Rubric (Formative Only)")
        st.table(
            [
                {
                    "Criterion": r["criterion"],
                    "Prototype Output Indicator": r["prototype"],
                    "Self-Check Question": r["self_check"],
                }
                for r in EVALUATION_RUBRIC
            ]
        )

        st.markdown("#### Cyclic Refinement Framework (Conceptual / Planned Evaluation Lens)")
        st.write(
            "In planned curriculum evaluations (not administered in this zero-data app), the Cyclic Refinement "
            "Framework examines four dimensions: Computational Thinking (CT), Programming Proficiency, Affective "
            "Outcomes (intrinsic motivation, self-efficacy, and programming anxiety), and Metacognitive Monitoring "
            "(AI-use logs and reflection workbooks), with AIERS and AIMS serving strictly as conceptual lenses. "
            "Any target improvements are treated as ambitious goals to be validated with clear instruments and "
            "rubrics rather than claimed as achieved empirical results."
        )

        st.markdown("#### Prototype Output vs. Validated Output")
        st.write(
            "**Prototype Output** refers to exploratory code, pseudocode, and Socratic dialogues created inside "
            "this RAM-only sandbox (representing 5 initial tasks from our 20-bridge-task and 50-prompt-template "
            "Prototype roadmap). **Validated Output** refers to artifacts verified against boundary test suites "
            "and instructor-aligned rubrics. Not all roadmap items are validated yet, and no participant data is logged."
        )

        st.markdown("#### Three Core Educational Gaps & Structural Sustainability")
        st.write(
            "The Trio Partnership Logic Bridge addresses the **teaching–learning gap** (connecting lecture math to "
            "code), the **pedagogical–technology gap** (constraining ChatGPT 5.4 and Gemini 3.1 Pro to Socratic ZPD "
            "scaffolding), and the **learning–technology gap** (enforcing the 15-minute solo Think SRL Contract). "
            "For long-term sustainability, departmental teaching teams maintain the Trio materials, institutional or "
            "lightweight API allocations cover platform costs, and pedagogical workflows are shared across faculty "
            "workshops."
        )


# =========================================================
# MAIN APPLICATION ENTRYPOINT
# =========================================================
def main() -> None:
    init_session_state()
    inject_global_styles()
    render_splash_or_transition_hook()
    render_top_shell()

    stage = st.session_state.active_stage
    if stage == STAGES[0]:
        render_stage_one_home()
    elif stage == STAGES[1]:
        render_stage_two_workspace()
    elif stage == STAGES[2]:
        render_stage_three_audit_and_reflection()
    else:
        render_stage_one_home()


if __name__ == "__main__":
    main()
