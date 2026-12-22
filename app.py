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
# FUTURE SPLASH / TRANSITION ANIMATION HOOK (DO NOT IMPLEMENT NOW)
# =========================================================
# Reserved asset paths for future splash/transition integration:
# - Sitting mascot asset:  "assets/cat_sit.jpg"
# - Standing mascot asset: "assets/cat_stand.jpg"
def render_splash_or_transition_hook() -> None:
    """Placeholder hook for future splash and stage-transition animations."""
    pass


# =========================================================
# PROJECT METADATA, ETHICS NOTICE & PEDAGOGICAL CONSTANTS
# =========================================================
ETHICS_BANNER_TEXT = (
    "RSLEIHE 2026-27 · Zero-Data Ethics Mode · RAM-Only · No Participant Data Collected"
)

STAGES = [
    "Stage 1 · Home & Solo Think",
    "Stage 2 · Bridge Workspace",
    "Stage 3 · Audit & Reflection",
]

ROLES = {
    "Algorithm Designer": {
        "short": "Maps the everyday math rule into plain steps before coding.",
        "detail": (
            "Focuses on mathematical invariants, boundary cases (like 0 or empty inputs), and clear "
            "pseudocode before any Python syntax is written."
        ),
        "third_eye": "Checks whether the Coder's loop matches the original math rule.",
    },
    "Coder": {
        "short": "Turns the plain-English steps into clean Python code.",
        "detail": (
            "Translates decomposed steps into readable Python, verifies exact return types, and runs "
            "the RAM sandbox tests."
        ),
        "third_eye": "Flags Product Halting Points when syntax errors block progress.",
    },
    "Auditor": {
        "short": "Acts as the 'Third Eye' to test edge cases and check AI hints.",
        "detail": (
            "Tests zero, one-item, and tricky boundary inputs, and ensures nobody blindly copy-pastes "
            "from the AI Agent without understanding."
        ),
        "third_eye": "Challenges assumptions and verifies every AI claim independently.",
    },
}

FOUR_BRIDGE_STAGES = [
    ("1. Mathematical Logic", "State the everyday rule, invariants, and boundary cases in plain English."),
    ("2. Algorithmic Decomposition", "Break the rule into small step-by-step actions before writing syntax."),
    ("3. Python Implementation", "Translate each step into clean Python and verify with small examples."),
    ("4. GenAI Reflection", "Compare your reasoning with Socratic AI clues and note any edge cases caught."),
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
# 5 BEGINNER-FRIENDLY PROTOTYPE TASKS (EVERYDAY MATH)
# =========================================================
PROTOTYPE_TASKS: List[Dict[str, Any]] = [
    {
        "id": "pocket_money_savings",
        "number": 1,
        "status": "Prototype",
        "domain": "Loops & Sequences",
        "title": "Task 1: Weekly Pocket Money Savings",
        "goal": (
            "You start Week 1 with `start` dollars in your piggy bank, and each new week you add `step` "
            "more dollars than the week before. Return the total money saved after `weeks` weeks."
        ),
        "math_steps": [
            "Week 1 deposit = `start`",
            "Week 2 deposit = `start + step`",
            "Week k deposit = `start + (k - 1) * step`",
            "Add up all deposits from Week 1 to Week `weeks`.",
        ],
        "example_table": [
            {"Week": "Week 1", "Deposit Added": "$10", "Running Total": "$10"},
            {"Week": "Week 2", "Deposit Added": "$10 + $5 = $15", "Running Total": "$25"},
            {"Week": "Week 3", "Deposit Added": "$10 + $10 = $20", "Running Total": "$45"},
        ],
        "watch_out": "Week 1 adds `start + 0 * step` (not `1 * step`), and `weeks == 0` should return `0`.",
        "function_name": "total_savings",
        "starter_code": """def total_savings(start, step, weeks):
    # Example: start=10, step=5, weeks=3 -> 10 + 15 + 20 = 45
    total = 0
    # TODO: Loop over each week and add that week's deposit to total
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
            "Use `for w in range(weeks):` where `w` starts at `0` for Week 1.",
            "Inside the loop, Week `w + 1` adds `start + w * step` to `total`.",
            "If `weeks == 0`, `range(0)` runs zero times and returns `0` automatically.",
        ],
    },
    {
        "id": "taxi_tiered_fare",
        "number": 2,
        "status": "Prototype",
        "domain": "If–Else & Boundaries",
        "title": "Task 2: Taxi Meter Tiered Pricing",
        "goal": (
            "Calculate the taxi fare in HKD for `km` kilometers (`km >= 0`): "
            "$30 flat fare for the first 2 km (including 0–2 km), plus $8 for each extra km after 2 km."
        ),
        "math_steps": [
            "If `km <= 0`: fare is `$0` (no ride taken).",
            "If `0 < km <= 2`: fare is a flat `$30`.",
            "If `km > 2`: fare is `30 + 8 * (km - 2)`.",
        ],
        "example_table": [
            {"Distance": "0 km", "Rule Applied": "No ride", "Fare": "$0"},
            {"Distance": "2 km", "Rule Applied": "First 2 km flat rate", "Fare": "$30"},
            {"Distance": "5 km", "Rule Applied": "$30 + $8 × (5 - 2)", "Fare": "$54"},
        ],
        "watch_out": "Do not multiply all `5 km` by `$8`—only the extra kilometers above 2 km cost `$8` each.",
        "function_name": "taxi_fare",
        "starter_code": """def taxi_fare(km):
    # Example: km=5 -> 30 + 8 * (5 - 2) = 54
    # TODO: Handle km <= 0, km <= 2, and km > 2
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
            "Check `if km <= 0:` first and return `0`.",
            "Next check `elif km <= 2:` and return `30`.",
            "Otherwise return `30 + 8 * (km - 2)`.",
        ],
    },
    {
        "id": "share_candies_gcd",
        "number": 3,
        "status": "Prototype",
        "domain": "While Loop & Modulo",
        "title": "Task 3: Share Candies Equally (GCD)",
        "goal": (
            "You have `a` strawberry candies and `b` lemon candies. Find the largest equal gift-bag size "
            "that divides both `a` and `b` with zero leftovers (Greatest Common Divisor)."
        ),
        "math_steps": [
            "The remainder `a % b` shares the exact same common divisors as `(a, b)`.",
            "Repeat `(a, b) -> (b, a % b)` while `b != 0`.",
            "When `b` reaches `0`, `a` is the largest equal bag size.",
        ],
        "example_table": [
            {"Step": "Start", "a (Strawberry)": "12", "b (Lemon)": "8", "a % b": "4"},
            {"Step": "Next", "a (Strawberry)": "8", "b (Lemon)": "4", "a % b": "0"},
            {"Step": "Done", "a (Strawberry)": "4", "b (Lemon)": "0", "a % b": "Answer = 4"},
        ],
        "watch_out": "Update both variables together (`a, b = b, a % b`) so `a` is not overwritten too early.",
        "function_name": "share_candies",
        "starter_code": """def share_candies(a, b):
    # Example: share_candies(12, 8) -> 4
    # TODO: Use while b != 0 and simultaneous assignment a, b = b, a % b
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
            "Write `while b != 0:` to keep reducing the remainder.",
            "Inside the loop, write `a, b = b, a % b` on one line.",
            "After the loop ends, `return a`.",
        ],
    },
    {
        "id": "simple_probability_pairs",
        "number": 4,
        "status": "Prototype",
        "domain": "Lists & Counting Pairs",
        "title": "Task 4: Simple Probability & Counting Pairs",
        "goal": (
            "Given a small list of ticket numbers `tickets`, count how many distinct pairs `(i, j)` with `i < j` "
            "have an even sum, and return `even_pairs / total_pairs` rounded to 2 decimals (return `0.0` if fewer than 2 tickets)."
        ),
        "math_steps": [
            "If `len(tickets) < 2`, no pairs can be formed -> return `0.0`.",
            "Check every pair `(tickets[i], tickets[j])` where `i < j`.",
            "Probability = `(number of even-sum pairs) / (total pairs checked)`.",
        ],
        "example_table": [
            {"Tickets": "[1, 2, 3]", "All Pairs (i < j)": "(1,2), (1,3), (2,3)", "Even Sums": "(1,3) -> 1 of 3 = 0.33"},
            {"Tickets": "[2, 4]", "All Pairs (i < j)": "(2,4)", "Even Sums": "(2,4) -> 1 of 1 = 1.0"},
        ],
        "watch_out": "Guard `len(tickets) < 2` first so you never divide by `0`.",
        "function_name": "even_pair_prob",
        "starter_code": """def even_pair_prob(tickets):
    # Example: tickets=[1, 2, 3] -> 1 even-sum pair out of 3 -> 0.33
    if len(tickets) < 2:
        return 0.0
    # TODO: Count total pairs and pairs where (tickets[i] + tickets[j]) % 2 == 0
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
            "Use two nested loops: `for i in range(len(tickets)):` and `for j in range(i + 1, len(tickets)):`.",
            "Increment `total_pairs += 1`, and if `(tickets[i] + tickets[j]) % 2 == 0`, increment `even_pairs += 1`.",
            "Return `round(even_pairs / total_pairs, 2)`.",
        ],
    },
    {
        "id": "logic_silly_edge_cases",
        "number": 5,
        "status": "Prototype",
        "domain": "Logic Truth & Edge Cases",
        "title": "Task 5: Logic Truth & Silly Edge Cases",
        "goal": (
            "Check if a list of quiz scores `scores` passes the rule: 'If the list is non-empty (`P`), then the "
            "average score must be at least 50 (`Q`).' Return `True` if the rule holds, or `False` if it fails."
        ),
        "math_steps": [
            "In logic, 'If P then Q' (`P -> Q`) is `True` whenever `P` is `False` (an empty list `[]` has no failing scores!).",
            "When `scores` is non-empty, compute `sum(scores) / len(scores) >= 50`.",
            "Empty list `[]` -> `True`; `[40, 40]` -> `False`; `[60, 40]` -> `True`.",
        ],
        "example_table": [
            {"Scores List": "[] (Empty)", "Logic Rule (If non-empty -> avg >= 50)": "Premise is False (vacuously True)", "Result": "True"},
            {"Scores List": "[60, 40]", "Logic Rule (If non-empty -> avg >= 50)": "Average = 50.0 >= 50", "Result": "True"},
            {"Scores List": "[30, 40]", "Logic Rule (If non-empty -> avg >= 50)": "Average = 35.0 < 50", "Result": "False"},
        ],
        "watch_out": "An empty list `[]` must return `True` without crashing on `sum(scores) / len(scores)`!",
        "function_name": "passes_class_rule",
        "starter_code": """def passes_class_rule(scores):
    # Example: [] -> True, [60, 40] -> True, [30, 40] -> False
    # TODO: Check empty edge case first, then check average >= 50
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
            "First handle the silly/empty edge case: `if len(scores) == 0: return True`.",
            "Next compute `avg = sum(scores) / len(scores)`.",
            "Return `avg >= 50`.",
        ],
    },
]

PROMPT_LIBRARY = [
    {
        "tool": "ChatGPT · Logic Mode",
        "label": "Check My Math Steps First",
        "prompt": (
            "I finished my 15-minute solo Think phase. Do NOT write full Python code. "
            "Check whether my plain-English steps cover zero and empty edge cases."
        ),
    },
    {
        "tool": "Gemini · Debug Mode",
        "label": "Trace One Small Example",
        "prompt": (
            "My code fails on a small test case. Walk me through how the variables change "
            "for one example and ask me a question so I can fix the bug myself."
        ),
    },
    {
        "tool": "Auditor · Third-Eye Mode",
        "label": "Try to Break My Solution",
        "prompt": (
            "Act as a friendly code auditor. Suggest one tricky edge case (like 0, 1, or an empty list) "
            "that might break a beginner's solution, without giving away the answer."
        ),
    },
]

EVALUATION_RUBRIC = [
    {
        "criterion": "1. Everyday Math Clarity",
        "prototype": "Steps and boundary cases (0, 1, empty) are stated before writing code.",
        "self_check": "Can I explain the math rule with a tiny 3-number example?",
    },
    {
        "criterion": "2. Step-by-Step Decomposition",
        "prototype": "Code follows clear guard -> loop/calculation -> return structure.",
        "self_check": "Does every line in my function match one step of my plan?",
    },
    {
        "criterion": "3. Edge-Case Verification",
        "prototype": "Passes public examples and hidden boundary tests in RAM.",
        "self_check": "Did I test 0, 1 item, or an empty list?",
    },
    {
        "criterion": "4. Independent AI Ownership",
        "prototype": "Uses Socratic AI hints to learn rather than blind copy-pasting.",
        "self_check": "Could I rewrite this function from scratch without AI?",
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
        raise TimeoutException("Execution timed out (check for an infinite loop).")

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
            errors.append("Import statements are disabled in this beginner sandbox.")
        if isinstance(node, ast.Attribute):
            errors.append("Attribute access is disabled in this beginner sandbox.")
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
            errors.append(f"{type(node).__name__} is not needed for these beginner tasks.")
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in BLOCKED_NAMES:
                errors.append(f"Calling `{node.func.id}` is blocked for safety.")
        if isinstance(node, ast.Name):
            if node.id in BLOCKED_NAMES or (node.id.startswith("__") and node.id.endswith("__")):
                errors.append(f"Identifier `{node.id}` is blocked for safety.")
    return list(dict.fromkeys(errors))


def check_result_match(result: Any, expected: Any) -> Tuple[bool, str]:
    if result is None:
        return False, "Your function returned `None` (remember to use `return`)."
    if isinstance(expected, bool) and not isinstance(result, bool):
        return False, f"Expected `True` or `False`, got `{type(result).__name__}`."
    if isinstance(expected, int) and not isinstance(expected, bool) and isinstance(result, float):
        return False, "Expected a whole number (`int`), but got a decimal (`float`)."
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
            "message": f"Could not find function `{task['function_name']}`.",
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
            note = "Loop did not stop within 2 seconds."
        except ZeroDivisionError:
            actual = "ZeroDivisionError"
            ok = False
            note = "Tried dividing by zero on an edge case."
        except Exception as exc:
            actual = f"Error: {exc}"
            ok = False

        if ok:
            passed += 1
        elif not first_note and note:
            first_note = note

        details.append(
            {
                "Case": "Example" if t["public"] else "Edge Case",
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
        msg = "Nice work! All example checks and hidden edge cases passed in RAM."
        level = "correct"
    else:
        failed_pub = [d for d in details if d["public"] and not d["ok"]]
        if failed_pub:
            f = failed_pub[0]
            msg = f"Almost there! On input {f['Input']}, expected {f['Expected']} but got {f['Your Output']}."
        else:
            msg = "Your examples passed, but one hidden edge case (like 0 or empty) failed."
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
        return f"**Quick Math Check:** `{cleaned} = {val}`"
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
    Provides friendly guiding questions and clues without dumping full solutions.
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
            f"🐱 **Socratic Cat Rule ({mode}):** I won't hand over the full code, because figuring out the bridge "
            "yourself makes it stick!\n\n"
            f"- **Clue:** {task['hints'][0]}\n"
            f"- **Question for you ({role}):** What should `{task['function_name']}` return for `{task['hidden_tests'][0]['input']}`?"
        )

    if "audit" in ql or mode == "Auditor Mode":
        edge_in = task["hidden_tests"][0]["input"]
        return (
            f"🐱 **Auditor Mode · Third-Eye Check:**\n"
            f"- Try tracing `{task['function_name']}{edge_in}` by hand.\n"
            f"- Watch out for this common trap: {task['watch_out']}\n"
            "- Does your current code handle that case before doing any division or loops?"
        )

    if "pseudocode" in ql or "translate" in ql:
        return (
            f"🐱 **Plain-English Steps ({mode}):**\n"
            "1. **Guard:** Check edge cases first (like `0` or an empty list).\n"
            "2. **Step:** Compute or loop through the everyday math rule.\n"
            "3. **Return:** Send back the final result.\n\n"
            "Which step would you like to check together?"
        )

    if "edge" in ql or "check" in ql:
        edge_in = task["hidden_tests"][0]["input"]
        return (
            f"🐱 **Edge-Case Check ({mode}):**\n"
            f"What happens if someone calls `{task['function_name']}{edge_in}`? "
            "Trace your first `if` or `for` line with that input and tell me what it produces!"
        )

    if diag["syntax_error"]:
        return (
            f"🐱 **Gemini Debug Clue:** Python spotted a syntax issue on `{diag['syntax_error']}`. "
            "Check for a missing colon `:` at the end of `def`, `if`, or `for`, and check 4-space indentation."
        )

    if diag["has_print"] and not diag["has_return"]:
        return (
            "🐱 **Gemini Debug Clue:** You used `print(...)`, which displays text on screen, "
            "but the test checker needs `return ...` to receive your answer."
        )

    if task["id"] == "share_candies_gcd" and diag["sequential_overwrite"]:
        return (
            "🐱 **Gemini Debug Clue:** Writing `a = b` before `b = a % b` erases the old value of `a`. "
            "Try updating both in one line: `a, b = b, a % b`."
        )

    if "stuck" in ql or "hint" in ql:
        return (
            f"🐱 **Friendly Hint ({mode}):**\n"
            f"- {task['hints'][0]}\n"
            f"- Try testing your idea on `{task['public_tests'][0]['input']}` first!"
        )

    if feedback and not feedback.get("ok"):
        return (
            f"🐱 **Clue from Your Last Run:** {feedback['message']}\n\n"
            "Compare your code with the **Example** table on the left—where does your calculation differ?"
        )

    return (
        f"🐱 **Cat Tutor ({mode}):**\n"
        f"Let's work on **{task['title']}** together! Tell me what your plan is in one sentence, "
        "or click one of the quick buttons above."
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
            "explain_loop": False,
            "tested_edges": False,
            "no_blind_copy": False,
            "checked_counterexample": False,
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
        "explain_loop": False,
        "tested_edges": False,
        "no_blind_copy": False,
        "checked_counterexample": False,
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

        /* Friendly dark-navy canvas with generous top breathing room so banner never clips */
        .stApp {
            background: radial-gradient(circle at 20% 10%, #162038 0%, #0D1426 55%, #090E1A 100%);
            color: #E2E8F0;
        }
        .block-container {
            padding-top: 3.3rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1380px !important;
        }

        /* Compact, Unclipped Top Ethics Status Bar */
        .top-ethics-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            padding: 0.65rem 1.15rem;
            border-radius: 999px;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(52, 211, 153, 0.45);
            color: #A7F3D0;
            font-size: 0.82rem;
            font-weight: 700;
            margin-bottom: 1.15rem;
        }
        .top-ethics-pill {
            padding: 0.16rem 0.62rem;
            border-radius: 999px;
            background: rgba(6, 78, 59, 0.85);
            border: 1px solid rgba(52, 211, 153, 0.55);
            color: #6EE7B7;
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        /* Hero Bubble Card & Typography Hierarchy */
        .hero-bubble {
            padding: 1.65rem 1.9rem;
            border-radius: 24px;
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.82) 0%, rgba(15, 23, 42, 0.9) 100%);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(99, 102, 241, 0.35);
            box-shadow: 0 14px 36px rgba(2, 6, 23, 0.48);
            margin-bottom: 1.15rem;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .hero-bubble:hover {
            transform: translateY(-2px);
            border-color: rgba(56, 189, 248, 0.55);
            box-shadow: 0 18px 40px rgba(56, 189, 248, 0.14);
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
            margin: 0 0 0.35rem 0;
            background: linear-gradient(90deg, #F8FAFC 0%, #38BDF8 50%, #A78BFA 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.02em;
        }
        .hero-welcome-h2 {
            font-size: 1.32rem;
            font-weight: 700;
            color: #F1F5F9;
            margin: 0 0 0.3rem 0;
        }
        .hero-one-liner {
            font-size: 1.02rem;
            color: #CBD5E1;
            margin: 0;
            line-height: 1.5;
        }

        /* Soft Bubble Cards & Expanders with Hover Lift */
        .soft-bubble {
            padding: 1.05rem 1.25rem;
            border-radius: 20px;
            background: rgba(30, 41, 59, 0.62);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(148, 163, 184, 0.24);
            box-shadow: 0 8px 22px rgba(2, 6, 23, 0.32);
            margin-bottom: 0.85rem;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .soft-bubble:hover {
            transform: translateY(-3px) scale(1.015);
            border-color: rgba(56, 189, 248, 0.55);
            box-shadow: 0 12px 28px rgba(56, 189, 248, 0.14);
        }

        /* Style Streamlit Expanders as Clickable Rounded Bubbles */
        div[data-testid="stExpander"] {
            border-radius: 20px !important;
            background: rgba(30, 41, 59, 0.65) !important;
            border: 1px solid rgba(148, 163, 184, 0.26) !important;
            box-shadow: 0 8px 20px rgba(2, 6, 23, 0.28) !important;
            margin-bottom: 0.75rem !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
        }
        div[data-testid="stExpander"]:hover {
            transform: translateY(-3px) scale(1.01) !important;
            border-color: rgba(56, 189, 248, 0.6) !important;
            box-shadow: 0 12px 26px rgba(56, 189, 248, 0.16) !important;
        }
        div[data-testid="stExpander"] summary {
            font-size: 1rem !important;
            font-weight: 700 !important;
            color: #F8FAFC !important;
            padding: 0.45rem 0.6rem !important;
        }

        /* Unified Pill Buttons & Primary CTA */
        .stButton > button {
            border-radius: 14px !important;
            font-weight: 700 !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
        }
        .stButton > button:hover {
            transform: translateY(-3px) scale(1.03) !important;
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
            background: rgba(30, 41, 59, 0.85);
            border: 1px solid rgba(56, 189, 248, 0.35);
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

        /* Friendly Status Bubbles */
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
            transform: translateY(-3px) scale(1.015);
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
            <span class='top-ethics-pill'>Offline Pilot Completed · Session State Only</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav1, nav2, nav3, nav4 = st.columns([1.35, 1.35, 1.35, 0.75], gap="small")
    with nav1:
        if st.button(
            "🏠 Stage 1 · Home",
            type="secondary",
            use_container_width=True,
        ):
            st.session_state.active_stage = STAGES[0]
            st.rerun()
    with nav2:
        if st.button(
            "💻 Stage 2 · Workspace",
            type="secondary",
            use_container_width=True,
        ):
            st.session_state.active_stage = STAGES[1]
            st.rerun()
    with nav3:
        if st.button(
            "🔍 Stage 3 · Audit & Reflect",
            type="secondary",
            use_container_width=True,
        ):
            st.session_state.active_stage = STAGES[2]
            st.rerun()
    with nav4:
        if st.button("↺ Reset", help="Clear all session state in RAM", use_container_width=True):
            clear_ram_session()
            st.rerun()

    st.caption(
        f"Current View: **{st.session_state.active_stage}** · "
        f"Active Role: **{st.session_state.active_role}** · "
        f"Tasks Completed in RAM: **{len(st.session_state.completed_tasks)}/{len(PROTOTYPE_TASKS)}**"
    )


# =========================================================
# STAGE 1: BEGINNER-FRIENDLY HOME & CLICKABLE BUBBLES
# =========================================================
def render_stage_one_home() -> None:
    st.markdown(
        """
        <div class='hero-bubble'>
            <span class='small-badge'>HK Dept. of Mathematics &amp; Information Technology · Prototype</span>
            <h1 class='brand-gradient-title'>Logic Bridge Lab</h1>
            <h2 class='hero-welcome-h2'>Welcome to Logic Bridge Lab</h2>
            <p class='hero-one-liner'>
                Bridge high-school math to Python by thinking first, pairing, then asking the Socratic cat.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Single dominant primary CTA so a beginner knows in 3 seconds what to click
    if st.button("Start 15-Minute Solo Think →", type="primary", use_container_width=True):
        if st.session_state.think_timer_start is None:
            st.session_state.think_timer_start = time.time()
        st.session_state.selected_task_id = PROTOTYPE_TASKS[0]["id"]
        st.session_state.active_stage = STAGES[1]
        st.rerun()

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Clean vertical flow of clickable bubbles (secondary explanations collapsed by default)
    with st.expander(f"🧭 My Role ({st.session_state.active_role})", expanded=True):
        chosen_role = st.radio(
            "Choose your rotation role:",
            options=list(ROLES.keys()),
            index=list(ROLES.keys()).index(st.session_state.active_role),
            horizontal=True,
        )
        if chosen_role != st.session_state.active_role:
            st.session_state.active_role = chosen_role
            st.rerun()
        st.caption(f"**{st.session_state.active_role}:** {ROLES[st.session_state.active_role]['short']}")

    with st.expander("📜 15-Minute Think-First Rule (SRL Contract)", expanded=False):
        st.session_state.srl_solo_goal = st.text_input(
            "One-line solo math plan (stored in RAM only):",
            value=st.session_state.srl_solo_goal,
            placeholder="e.g., Write down the weekly savings steps before asking the Cat Agent.",
        )
        st.session_state.srl_contract_signed = st.checkbox(
            "I will think on my own first before asking GenAI for hints.",
            value=st.session_state.srl_contract_signed,
        )
        t_col1, t_col2 = st.columns([1.0, 1.4])
        with t_col1:
            if st.button("⏱️ Start / Restart 15-Min Timer", use_container_width=True):
                st.session_state.think_timer_start = time.time()
                st.rerun()
        with t_col2:
            if st.session_state.think_timer_start is not None:
                elapsed = int(time.time() - st.session_state.think_timer_start)
                rem = max(0, 15 * 60 - elapsed)
                mins, secs = divmod(rem, 60)
                st.caption(f"Solo Think timer running: **{mins:02d}:{secs:02d}** left in RAM.")
            else:
                st.caption("Optional 15-minute pacing timer (RAM-only).")

    with st.expander("🐱 Meet the Cat AI Agent", expanded=False):
        st.write(
            "In Stage 2, the standing Orange Cat sits in the right panel as your Socratic tutor. "
            "It gives guiding questions and small clues—never full copy-paste answers—and your conversation "
            "remains strictly session-only in RAM."
        )

    with st.expander("🎓 Pilot Context & Teacher Guidance", expanded=False):
        st.write(
            "Designed for introductory Python courses in the Department of Mathematics and Information Technology "
            "(Sep–Dec 2026 pilot context). Teachers act as Learning Designers and Ethical Mentors, pacing the "
            "Think–Pair–GenAI cycle and helping students bridge teaching–learning, pedagogical–technology, and "
            "learning–technology gaps. Because no ethics approval covers participant data collection, zero data "
            "is logged or saved."
        )

    with st.expander("🧩 Why Trio Partnership?", expanded=False):
        st.write(
            "Students work as Active Co-creators rotating across Algorithm Designer, Coder, and Auditor roles. "
            "The Auditor acts as an independent 'Third Eye' to catch edge cases, prevent Product Halting Points, "
            "and verify GenAI clues instead of blindly copying code."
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
                Socratic Logic &amp; Debug Tutor
            </div>
            <div class='cat-privacy-caption'>
                Agent conversation is session-only and never saved or transmitted.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not is_open:
        if st.button("🐱 Open AI Agent", type="primary", use_container_width=True):
            st.session_state.cat_agent_open = True
            st.rerun()
        return

    if st.button("Collapse to Standing Idle", use_container_width=True):
        st.session_state.cat_agent_open = False
        st.rerun()

    selected_mode = st.selectbox(
        "Tutor Mode",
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

    chat_box = st.container(height=250)
    with chat_box:
        if not st.session_state.agent_chat:
            with st.chat_message("assistant"):
                st.markdown(
                    f"Meow! I'm ready in **{st.session_state.agent_mode}**. Ask me for a clue on "
                    f"`{task['function_name']}`—I'll guide your thinking without giving away the answer."
                )
        for msg in st.session_state.agent_chat[-10:]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    prompt_in = st.chat_input("Ask the Cat Agent for a clue...", key=f"cat_input_{task['id']}")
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
            "Choose a Prototype Task",
            options=task_ids,
            index=task_ids.index(st.session_state.selected_task_id),
            format_func=lambda tid: (
                f"{'✅ ' if tid in st.session_state.completed_tasks else '🎯 '}"
                f"{get_task_by_id(tid)['title']}  ({get_task_by_id(tid)['status']})"
            ),
            label_visibility="collapsed",
        )
        if chosen_tid != st.session_state.selected_task_id:
            st.session_state.selected_task_id = chosen_tid
            st.rerun()

    with top_role_col:
        role_val = st.selectbox(
            "Current Role",
            options=list(ROLES.keys()),
            index=list(ROLES.keys()).index(st.session_state.active_role),
            label_visibility="collapsed",
        )
        if role_val != st.session_state.active_role:
            st.session_state.active_role = role_val
            st.rerun()

    task = get_task_by_id(st.session_state.selected_task_id)
    feedback = st.session_state.task_feedback.get(task["id"])

    # 3-Column Layout: Left Task & Math Logic | Center Python Sandbox | Right Cat AI Agent
    left_col, center_col, right_col = st.columns([1.25, 1.55, 1.0], gap="medium")

    # LEFT COLUMN: FRIENDLY TASK & EVERYDAY MATH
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

        st.markdown("**Step-by-Step Math Idea**")
        for step in task["math_steps"]:
            st.markdown(f"- {step}")

        st.markdown("**Example**")
        st.table(task["example_table"])

        st.markdown(
            f"""
            <div class='soft-bubble' style='border-left: 4px solid #F59E0B;'>
                <b>⚠️ Watch out for:</b> {task['watch_out']}
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("💡 Need a gentle hint?", expanded=False):
            for idx, h in enumerate(task["hints"], start=1):
                st.markdown(f"**Hint {idx}:** {h}")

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
            "Python Code Editor",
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

        st.markdown("**Output & Test Results (RAM Only)**")
        if not feedback:
            st.caption("Click **▶ Run Code** to check your function on examples and edge cases.")
        else:
            lvl = feedback.get("level", "partial")
            if lvl == "correct":
                st.markdown(
                    f"<div class='feedback-ok'><b>Passed ({feedback['passed']}/{feedback['total']}):</b> {feedback['message']}</div>",
                    unsafe_allow_html=True,
                )
            elif lvl == "error":
                st.markdown(
                    f"<div class='feedback-err'><b>Check Syntax / Runtime:</b> {feedback['message']}</div>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"<div class='feedback-warn'><b>Keep Going ({feedback['passed']}/{feedback['total']}):</b> {feedback['message']}</div>",
                    unsafe_allow_html=True,
                )

            details = feedback.get("details", [])
            if details:
                clean_rows = [
                    {
                        "Check": d["Case"],
                        "Input": d["Input"],
                        "Expected": d["Expected"],
                        "Your Output": d["Your Output"],
                        "Result": "✅ Pass" if d["ok"] else "❌ Fail",
                    }
                    for d in details
                ]
                st.table(clean_rows)

    # RIGHT COLUMN: STANDING ORANGE CAT AI PANEL
    with right_col:
        render_orange_cat_panel(task)


# =========================================================
# STAGE 3: 3 SIMPLE STUDENT ACTIONS (COLLAPSED BACK-OFFICE DOCS)
# =========================================================
def render_stage_three_audit_and_reflection() -> None:
    st.markdown(
        """
        <div class='soft-bubble'>
            <span class='small-badge'>Stage 3 · Wrap-Up &amp; Self-Check</span>
            <h3 style='margin:0.2rem 0 0.3rem 0; color:#F8FAFC;'>Audit Your Thinking &amp; Reflect</h3>
            <p style='color:#CBD5E1; font-size:0.94rem; margin:0;'>
                Complete the quick self-audit and short reflection below. Everything stays strictly in your
                browser's RAM and clears automatically when you close this tab.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Bubble 1: Quick Self-Audit
    with st.expander("🔍 Quick Self-Audit", expanded=True):
        checks = st.session_state.audit_checks
        checks["explain_loop"] = st.checkbox(
            "I can explain my loop or if–else steps in my own words.",
            value=checks["explain_loop"],
        )
        checks["tested_edges"] = st.checkbox(
            "I tested zero, one-item, or empty edge inputs.",
            value=checks["tested_edges"],
        )
        checks["no_blind_copy"] = st.checkbox(
            "I did not blindly copy AI code without understanding every line.",
            value=checks["no_blind_copy"],
        )
        checks["checked_counterexample"] = st.checkbox(
            "I checked at least one counterexample or tricky boundary case.",
            value=checks["checked_counterexample"],
        )
        done_cnt = sum(1 for v in checks.values() if v)
        st.caption(f"Self-Audit Progress: **{done_cnt}/4** items checked (RAM-only).")

    # Bubble 2: My Reflection (RAM-only, not saved)
    with st.expander("📝 My Reflection (RAM-only, not saved)", expanded=True):
        st.session_state.reflect_q1 = st.text_input(
            "1. Which math idea was hardest to turn into Python?",
            value=st.session_state.reflect_q1,
            placeholder="e.g., Remembering that Week 1 starts with 0 extra steps.",
        )
        st.session_state.reflect_q2 = st.text_input(
            "2. What did the Cat AI Agent help you notice?",
            value=st.session_state.reflect_q2,
            placeholder="e.g., Tracing a small 3-item example showed where my loop was off by one.",
        )
        st.session_state.reflect_q3 = st.text_input(
            "3. What edge case did you catch?",
            value=st.session_state.reflect_q3,
            placeholder="e.g., Returning True when the scores list is empty [].",
        )
        st.caption("Session-only scratchpad: nothing is saved, exported, or uploaded.")

    # Bubble 3: Guides, Templates & Rubric (Collapsed by default)
    with st.expander("📚 Guides, Templates & Rubric", expanded=False):
        st.markdown("#### Socratic Prompt Templates")
        for item in PROMPT_LIBRARY:
            st.markdown(f"- **{item['tool']} — {item['label']}:** `{item['prompt']}`")

        st.markdown("#### 4-Stage Logic Bridge Guide")
        for stage_title, stage_desc in FOUR_BRIDGE_STAGES:
            st.markdown(f"- **{stage_title}:** {stage_desc}")

        st.markdown("#### Local Self-Check Rubric (Formative Only)")
        st.table(
            [
                {
                    "Area": r["criterion"],
                    "Prototype Output Indicator": r["prototype"],
                    "Self-Check Question": r["self_check"],
                }
                for r in EVALUATION_RUBRIC
            ]
        )

        st.markdown("#### Prototype Output vs. Validated Output")
        st.write(
            "**Prototype Output** refers to exploratory code, pseudocode, and Socratic cat clues produced inside "
            "this RAM-only sandbox during learning. **Validated Output** refers to solutions that pass all "
            "public and hidden boundary checks and survive independent peer/auditor review. Neither output is "
            "stored or used as empirical research data."
        )

        st.markdown("#### Three Core Gaps & Ethics Reflection")
        st.write(
            "Logic Bridge Lab addresses the **Teaching–Learning Gap** (connecting classroom math steps to Python), "
            "the **Pedagogical–Technology Gap** (keeping GenAI Socratic rather than answer-dumping), and the "
            "**Learning–Technology Gap** (encouraging a 15-minute solo Think phase before AI hints). Offline pilot "
            "activities in MIT introductory Python courses (Sep–Dec 2026) operate without data-collection ethics "
            "approval, so this app collects zero participant data."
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
