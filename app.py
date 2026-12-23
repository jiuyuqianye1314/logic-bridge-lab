from __future__ import annotations

import ast
import base64
from contextlib import contextmanager
import html as html_lib
from pathlib import Path
import re
import signal
import threading
import time
from typing import Any, Dict, List, Tuple

import streamlit as st
from streamlit_ace import st_ace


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
# FUTURE SPLASH & DESKTOP-TO-VS-CODE ANIMATION HOOK (NOT ACTIVE YET)
# =========================================================
# Reserved local assets for future opening splash and desktop-to-VS-Code transition:
# - Sitting mascot asset:  "assets/cat_sit.jpg"
# - Standing mascot asset: "assets/cat_stand.jpg"
# Hook point: invoke `render_splash_or_transition_hook()` right before `render_top_header()`.
def render_splash_or_transition_hook() -> None:
    """Clean placeholder hook for future splash and transition animations."""
    pass


# =========================================================
# LOCKED PROJECT TERMS, ETHICS & PEDAGOGICAL CONSTANTS
# =========================================================
PROJECT_TITLE = (
    "GenAI-Enabled Math to Programming Transition for HK Department of Mathematics "
    "and Information Technology Undergraduates"
)

ETHICS_BANNER_TEXT = (
    "Offline Pilot Completed · No Ethics Approval for Data Collection · RAM-Only · Zero Participant Data Collected"
)

WORKFLOW_STAGES = [
    "Think",
    "Pair",
    "GenAI Support",
    "Audit",
    "Reflect",
]

CONCEPT_CHIPS = [
    "Modulo (%)",
    "while loop",
    "Invariant",
    "// versus /",
    "Function reuse",
    "Tuples",
    "Guard clauses",
    "Testing mindset",
    "Debugging",
    "Coprime",
    "Accumulator",
]

TRIO_ROLES = {
    "Algorithm Designer": {
        "focus": "Defines Mathematical Logic & Algorithmic Decomposition before syntax is written.",
        "third_eye": "Checks that loop updates and guards preserve the mathematical invariant.",
    },
    "Coder": {
        "focus": "Implements decomposed steps in Python and monitors variable traces in the sandbox.",
        "third_eye": "Flags Production Halting Points for targeted Gemini Debug Mode (3.1 Pro) inspection.",
    },
    "Auditor": {
        "focus": "Leads GenAI Reflection and audits AI clues and boundary counterexamples.",
        "third_eye": "Acts as the independent Third Eye preventing blind copy-pasting under the SRL Contract.",
    },
}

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
# 5 BEGINNER-FRIENDLY PROTOTYPE BRIDGE TASKS (20-TASK ROADMAP)
# =========================================================
PROTOTYPE_TASKS: List[Dict[str, Any]] = [
    {
        "id": "deposit_sequence_loop",
        "short_title": "Task 1 · Deposit Loop",
        "title": "Bridge Task 1: Arithmetic Sequences & Deposit Loop",
        "status": "Prototype",
        "pedagogy": "SBL · Sequences & Accumulation",
        "goal": (
            "You deposit `start` dollars in Week 1, and each new week you add `step` more dollars than "
            "the week before. Return the total savings after `weeks` weeks."
        ),
        "example_table": [
            {"Week": "Week 1", "Deposit": "10", "Running Total": "10"},
            {"Week": "Week 2", "Deposit": "10 + 5 = 15", "Running Total": "25"},
            {"Week": "Week 3", "Deposit": "15 + 5 = 20", "Running Total": "45"},
        ],
        "simple_rule": "For w in 0 .. weeks - 1: add (start + w * step) to total",
        "formal_latex": r"d_k = a_0 + (k - 1)\Delta, \quad S_n = \sum_{k=1}^{n} d_k = \frac{n}{2}\left(2a_0 + (n - 1)\Delta\right)",
        "watch_out": "Week 1 adds start + 0 * step (not 1 * step), and weeks == 0 must return 0.",
        "function_name": "total_deposits",
        "starter_code": """def total_deposits(start, step, weeks):
    # Stage: Mathematical Logic -> Algorithmic Decomposition -> Python Implementation
    # Example: start=10, step=5, weeks=3 -> 10 + 15 + 20 = 45
    total = 0
    # TODO: Accumulate weekly deposits across `weeks`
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
        "simulated_peer": {
            "inputs": "start (int), step (int), weeks (int >= 0)",
            "state_update": "Add start + w * step on each step w = 1 .. weeks",
            "stopping_condition": "Stop after `weeks` iterations and return `total`",
            "tags": ["Boundary differs (w=1..weeks vs 0..weeks-1)", "Variable role differs"],
        },
        "hints": [
            "In Python range(weeks) starts at w = 0, which corresponds to Week 1 (start + 0 * step).",
            "Update total = total + (start + w * step) inside the for loop.",
            "Check weeks == 0: the loop runs zero times and total stays 0.",
        ],
    },
    {
        "id": "tiered_fare_piecewise",
        "short_title": "Task 2 · Tiered Pricing",
        "title": "Bridge Task 2: Piecewise Function & Tiered Pricing",
        "status": "Prototype",
        "pedagogy": "SBL · Piecewise Domain Boundaries",
        "goal": (
            "Compute taxi fare in HKD for `km` kilometers (`km >= 0`): $0 for 0 km, $30 flat rate for "
            "the first 2 km (`0 < km <= 2`), plus $8 per extra km above 2 km."
        ),
        "example_table": [
            {"Distance": "0 km", "Rule": "Zero distance", "Fare": "0"},
            {"Distance": "2 km", "Rule": "Base 2 km flat fare", "Fare": "30"},
            {"Distance": "5 km", "Rule": "30 + 8 * (5 - 2)", "Fare": "54"},
        ],
        "simple_rule": "If km <= 0 -> 0 | Elif km <= 2 -> 30 | Else -> 30 + 8 * (km - 2)",
        "formal_latex": r"F(d) = \begin{cases} 0 & d \le 0 \\ 30 & 0 < d \le 2 \\ 30 + 8(d - 2) & d > 2 \end{cases}",
        "watch_out": "Only extra kilometers above 2 km are multiplied by $8, not the entire distance km.",
        "function_name": "tiered_fare",
        "starter_code": """def tiered_fare(km):
    # Example: km=5 -> 30 + 8 * (5 - 2) = 54
    # TODO: Implement piecewise conditions for km <= 0, km <= 2, and km > 2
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
        "simulated_peer": {
            "inputs": "km (int >= 0)",
            "state_update": "If km < 2 return 30; else return 30 + 8 * km",
            "stopping_condition": "Single conditional branch return",
            "tags": ["Boundary differs (km == 2)", "Marginal subtraction missing"],
        },
        "hints": [
            "Guard if km <= 0: return 0 first.",
            "Use elif km <= 2: return 30 so km == 2 stays in the flat bracket.",
            "For km > 2, subtract the base 2 km: 30 + 8 * (km - 2).",
        ],
    },
    {
        "id": "candies_euclidean_gcd",
        "short_title": "Task 3 · Euclidean GCD",
        "title": "Bridge Task 3: Sharing Candies Equally (Euclidean GCD)",
        "status": "Prototype",
        "pedagogy": "PBL · Invariants & Modulo Loop",
        "goal": (
            "You have `a` strawberry candies and `b` lemon candies. Find the largest equal gift-bag size "
            "that divides both `a` and `b` with zero remainder."
        ),
        "example_table": [
            {"Step": "Start", "a": "12", "b": "8", "Remainder (a % b)": "4"},
            {"Step": "Next", "a": "8", "b": "4", "Remainder (a % b)": "0"},
            {"Step": "Stop", "a": "4", "b": "0", "Remainder (a % b)": "Return 4"},
        ],
        "simple_rule": "While b != 0: update (a, b) = (b, a % b)  |  Return a",
        "formal_latex": r"\gcd(a, b) = \gcd(b, a \bmod b), \quad \text{base case: } \gcd(a, 0) = a",
        "watch_out": "Update a and b together (a, b = b, a % b) so a is not overwritten before a % b.",
        "function_name": "share_candies",
        "starter_code": """def share_candies(a, b):
    # Example: share_candies(12, 8) -> 4
    # TODO: Keep gcd(a, b) invariant while b != 0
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
        "simulated_peer": {
            "inputs": "a (int >= 0), b (int >= 0)",
            "state_update": "Set a = b, then set b = a % b inside while b > 0",
            "stopping_condition": "Stop when b == 0 and return b",
            "tags": ["Variable overwrite order differs", "Return variable differs"],
        },
        "hints": [
            "Loop while b != 0 so zero inputs like (9, 0) exit immediately.",
            "Use Python simultaneous tuple assignment: a, b = b, a % b.",
            "Once b == 0, the greatest common divisor is stored in a.",
        ],
    },
    {
        "id": "probability_counting_pairs",
        "short_title": "Task 4 · Counting Pairs",
        "title": "Bridge Task 4: Simple Probability & Counting Pairs",
        "status": "Prototype",
        "pedagogy": "SBL · Combinatorial Pairs & Guard Clauses",
        "goal": (
            "Given a list of numbered tokens `tokens`, count how many distinct pairs `(i, j)` with `i < j` "
            "have an even sum, and return `even_pairs / total_pairs` rounded to 2 decimals (`0.0` if fewer than 2 tokens)."
        ),
        "example_table": [
            {"Tokens": "[1, 2, 3]", "Distinct Pairs (i < j)": "(1,2), (1,3), (2,3)", "Probability": "1 / 3 = 0.33"},
            {"Tokens": "[2, 4]", "Distinct Pairs (i < j)": "(2,4)", "Probability": "1 / 1 = 1.0"},
        ],
        "simple_rule": "If len(tokens) < 2 -> 0.0  |  Else count pairs with (tokens[i] + tokens[j]) % 2 == 0",
        "formal_latex": r"P(\text{even sum}) = \frac{|\{(i, j) : 0 \le i < j < n,\ (t_i + t_j) \bmod 2 = 0\}|}{\binom{n}{2}}",
        "watch_out": "Check len(tokens) < 2 first so empty or 1-token lists never divide by zero.",
        "function_name": "even_pair_probability",
        "starter_code": """def even_pair_probability(tokens):
    # Example: [1, 2, 3] -> 1 even-sum pair out of 3 -> 0.33
    if len(tokens) < 2:
        return 0.0
    # TODO: Count total_pairs and even_pairs for i < j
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
        "simulated_peer": {
            "inputs": "tokens (list of ints)",
            "state_update": "Loop i in range(n) and j in range(n), check (tokens[i] + tokens[j]) % 2 == 0",
            "stopping_condition": "Return even_pairs / total_pairs",
            "tags": ["Boundary differs (j starts at 0 vs i + 1)", "Zero-length guard missing"],
        },
        "hints": [
            "Start the inner loop at j = i + 1 so each pair (i, j) is counted once with i < j.",
            "Track both total_pairs += 1 and even_pairs += 1 when (tokens[i] + tokens[j]) % 2 == 0.",
            "Use round(even_pairs / total_pairs, 2) for the return value.",
        ],
    },
    {
        "id": "logic_truth_counterexamples",
        "short_title": "Task 5 · Logic Counterexamples",
        "title": "Bridge Task 5: Logic Truth & Edge-Case Counterexamples",
        "status": "Prototype",
        "pedagogy": "PBL · Material Implication & Vacuous Truth",
        "goal": (
            "Audit the rule on quiz list `scores`: 'If `scores` is non-empty (`P`), then its average is at "
            "least 50 (`Q`).' Return `True` if the rule holds, or `False` if `scores` is a counterexample."
        ),
        "example_table": [
            {"Scores": "[] (Empty)", "Logic Check (P -> Q)": "Premise P is False -> vacuously True", "Output": "True"},
            {"Scores": "[60, 40]", "Logic Check (P -> Q)": "Average 50.0 >= 50", "Output": "True"},
            {"Scores": "[30, 40]", "Logic Check (P -> Q)": "Average 35.0 < 50 (Counterexample)", "Output": "False"},
        ],
        "simple_rule": "If len(scores) == 0 -> True  |  Else sum(scores) / len(scores) >= 50",
        "formal_latex": r"\Phi(S) \equiv (|S| > 0) \implies \left(\frac{1}{|S|}\sum_{x \in S} x \ge 50\right)",
        "watch_out": "An empty list [] has no failing scores, so it must return True without dividing by zero.",
        "function_name": "audit_score_rule",
        "starter_code": """def audit_score_rule(scores):
    # Example: [] -> True, [60, 40] -> True, [30, 40] -> False
    # TODO: Guard empty list first, then verify average >= 50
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
        "simulated_peer": {
            "inputs": "scores (list of numbers)",
            "state_update": "Compute avg = sum(scores) / len(scores) and check avg > 50",
            "stopping_condition": "Return boolean True or False",
            "tags": ["Boundary differs (> 50 vs >= 50)", "Empty list guard missing"],
        },
        "hints": [
            "Handle if len(scores) == 0: return True before dividing by len(scores).",
            "Compute avg = sum(scores) / len(scores).",
            "Use >= 50 so an exact average of 50.0 passes.",
        ],
    },
]

KNOWLEDGE_CARDS = [
    {
        "title": "1. Zero-Indexed Counting Loop",
        "latex": r"S_n = \sum_{w=0}^{n-1} (a_0 + w \cdot \Delta)",
        "python": "total = 0\nfor w in range(weeks):\n    total += start + w * step",
        "snippet": "\n# Minimal loop snippet\nfor w in range(weeks):\n    total += start + w * step\n",
    },
    {
        "title": "2. Empty / Zero Boundary Guard",
        "latex": r"|S| = 0 \implies \text{True} \quad (\text{avoid } \frac{0}{0})",
        "python": "if len(items) == 0:\n    return True",
        "snippet": "\n# Minimal boundary guard\nif len(scores) == 0:\n    return True\n",
    },
    {
        "title": "3. Simultaneous Tuple Swap (GCD)",
        "latex": r"(a, b) \leftarrow (b, a \bmod b)",
        "python": "while b != 0:\n    a, b = b, a % b",
        "snippet": "\n# Minimal simultaneous update\nwhile b != 0:\n    a, b = b, a % b\n",
    },
    {
        "title": "4. Distinct Pairs (i < j)",
        "latex": r"0 \le i < j < n",
        "python": "for i in range(len(tokens)):\n    for j in range(i + 1, len(tokens)):\n        pass",
        "snippet": "\n# Minimal distinct pair loop\nfor i in range(len(tokens)):\n    for j in range(i + 1, len(tokens)):\n        pass\n",
    },
]

SIMULATED_BOTTLENECKS = [
    {
        "id": "bn_range_off_by_one",
        "badge": "SIMULATED · SEQUENCE LOOP",
        "title": "Demo: 11 simulated students off by 1 in range()",
        "summary": "Students started Week 1 with `start + 1 * step` instead of `start + 0 * step`, inflating every total by `weeks * step`.",
        "math_rule": r"d_1 = a_0 + 0 \cdot \Delta, \quad d_k = a_0 + (k - 1)\Delta",
        "buggy_code": """def total_deposits(start, step, weeks):
    total = 0
    for w in range(1, weeks + 1):
        # Bug: adds w * step on Week 1 instead of (w - 1) * step
        total += start + w * step
    return total""",
        "discussion_prompt": "Ask the Auditor role: what does this buggy loop return when `weeks = 1`?",
    },
    {
        "id": "bn_assign_vs_eq",
        "badge": "SIMULATED · CONDITIONAL SYNTAX",
        "title": "Demo: 8 simulated students confused = assignment with == equality",
        "summary": "Writing `if km = 0:` triggers a SyntaxError because single `=` assigns a value rather than testing mathematical equality.",
        "math_rule": r"d = 0 \implies F(d) = 0",
        "buggy_code": """def tiered_fare(km):
    # Bug: '=' is variable assignment, '==' tests equality
    if km = 0:
        return 0
    return 30""",
        "discussion_prompt": "Compare mathematical `=` (assertion) vs. Python `=` (binding) and `==` (predicate).",
    },
    {
        "id": "bn_vacuous_empty",
        "badge": "SIMULATED · LOGIC GUARD",
        "title": "Demo: 9 simulated students hit ZeroDivisionError on empty []",
        "summary": "Computing `sum(scores) / len(scores)` before guarding `len(scores) == 0` fails vacuous truth on empty lists.",
        "math_rule": r"|S| = 0 \implies (|S| > 0 \rightarrow \bar{x} \ge 50) \equiv \text{True}",
        "buggy_code": """def audit_score_rule(scores):
    # Bug: crashes when scores == [] before checking premise
    avg = sum(scores) / len(scores)
    return avg >= 50""",
        "discussion_prompt": "Why does an empty quiz list satisfy 'If non-empty, average >= 50' without failing?",
    },
]

LOCAL_SELF_CHECK_RUBRIC = [
    {
        "construct": "Computational Thinking (CT)",
        "focus": "Decomposes mathematical definitions into inputs, loop/branch state transitions, and termination conditions prior to coding.",
        "status": "RAM-Only Self-Check",
    },
    {
        "construct": "Programming Proficiency",
        "focus": "Translates decompositions into valid Python syntax, zero-indexed bounds, and boundary guards without Production Halting Points.",
        "status": "RAM-Only Self-Check",
    },
    {
        "construct": "Affective Outcomes",
        "focus": "Monitors intrinsic motivation, self-efficacy, and reduced programming anxiety across SBL and PBL bridge tasks.",
        "status": "Conceptual Lens Only",
    },
    {
        "construct": "Metacognitive Monitoring (SRL)",
        "focus": "Honors the 15-minute solo Think contract, audits AI clues via Third-Eye checks, and logs math-to-Python habit shifts.",
        "status": "RAM-Only Self-Check",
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


def append_snippet_to_editor(task_id: str, snippet: str) -> None:
    """Callback for Knowledge Card 'Insert minimal example' without resetting editor state."""
    current = st.session_state.code_buffers.get(task_id, "")
    updated = current.rstrip() + "\n" + snippet.lstrip("\n")
    st.session_state.code_buffers[task_id] = updated
    st.session_state.ace_rev[task_id] = st.session_state.ace_rev.get(task_id, 0) + 1


# =========================================================
# SAFE RAM-ONLY PYTHON SANDBOX, TRACE & AMBER CALLOUT BUILDER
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


def build_amber_callout(error_kind: str, raw_detail: str, code: str) -> Tuple[str, str]:
    """
    Generate a 2-line plain-English + math-to-code mismatch banner above any raw Python traceback.
    """
    if error_kind == "SyntaxError":
        if re.search(r"if\s+[^=\n]+=[^=]", code):
            return (
                "Plain English: Python stopped because a single '=' was used inside an 'if' condition.",
                "Math-to-Code Mismatch: Math uses '=' to state equality, while Python uses '=' for assignment and '==' to compare values.",
            )
        return (
            f"Plain English: Python could not read your syntax ({raw_detail}).",
            "Math-to-Code Mismatch: Control blocks ('def', 'if', 'for', 'while') require a trailing ':' and consistent 4-space indentation.",
        )
    if error_kind == "ZeroDivisionError":
        return (
            "Plain English: Your code divided by zero on an empty or zero boundary case.",
            "Math-to-Code Mismatch: Guard domain boundaries (e.g., len(items) == 0) before evaluating ratios.",
        )
    if error_kind == "NoneReturn":
        return (
            "Plain English: Your function finished without returning a value (got None).",
            "Math-to-Code Mismatch: A mathematical function f(x) must output a value via 'return', not just 'print()'.",
        )
    if error_kind == "TypeMismatch":
        return (
            f"Plain English: Output type did not match the specification ({raw_detail}).",
            "Math-to-Code Mismatch: Distinguish exact integers ('//'), decimals ('/'), and boolean truth values (True/False).",
        )
    if error_kind == "Timeout":
        return (
            "Plain English: Your loop ran longer than 2 seconds without stopping.",
            "Math-to-Code Mismatch: Ensure your loop termination condition progresses strictly toward the base case.",
        )
    return (
        f"Plain English: Execution hit a Production Halting Point ({raw_detail}).",
        "Math-to-Code Mismatch: Trace your variables on a tiny 2-step input to verify where state updates diverge.",
    )


def check_result_match(result: Any, expected: Any) -> Tuple[bool, str, str]:
    if result is None:
        return False, "NoneReturn", "Function returned None."
    if isinstance(expected, bool) and not isinstance(result, bool):
        return False, "TypeMismatch", f"Expected bool, got {type(result).__name__}."
    if isinstance(expected, int) and not isinstance(expected, bool) and isinstance(result, float):
        return False, "TypeMismatch", "Expected int, got float."
    if isinstance(expected, float) and isinstance(result, (int, float)):
        return abs(float(result) - expected) < 1e-4, "", ""
    return (result == expected), "", ""


def evaluate_task_in_ram(code: str, task: Dict[str, Any]) -> Dict[str, Any]:
    """Run student code strictly in volatile RAM without writing any files or logs."""
    total_tests = len(task["public_tests"]) + len(task["hidden_tests"])

    if len(code) > 2500:
        callout = build_amber_callout("Limit", "Code exceeds 2,500 characters", code)
        return {
            "ok": False,
            "level": "error",
            "callout": callout,
            "traceback": "SandboxLimitError: Code exceeds 2,500 characters.",
            "message": "Code exceeds the 2,500-character sandbox limit.",
            "passed": 0,
            "total": total_tests,
            "details": [],
            "trace": [],
        }

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raw = f"SyntaxError: {exc.msg} (line {exc.lineno})"
        callout = build_amber_callout("SyntaxError", raw, code)
        return {
            "ok": False,
            "level": "error",
            "callout": callout,
            "traceback": f"Traceback (most recent call last):\n  File \"<ram_sandbox>\", line {exc.lineno}\n{raw}",
            "message": raw,
            "passed": 0,
            "total": total_tests,
            "details": [],
            "trace": [],
        }

    ast_errors = validate_ast(tree)
    if ast_errors:
        raw = " | ".join(ast_errors)
        callout = build_amber_callout("SandboxPolicy", raw, code)
        return {
            "ok": False,
            "level": "error",
            "callout": callout,
            "traceback": f"SandboxPolicyError: {raw}",
            "message": raw,
            "passed": 0,
            "total": total_tests,
            "details": [],
            "trace": [],
        }

    env: Dict[str, Any] = {"__builtins__": SAFE_BUILTINS}
    try:
        with time_limit(2):
            exec(compile(tree, filename="<ram_sandbox>", mode="exec"), env, env)
    except TimeoutException as exc:
        callout = build_amber_callout("Timeout", str(exc), code)
        return {
            "ok": False,
            "level": "error",
            "callout": callout,
            "traceback": f"TimeoutError: {exc}",
            "message": str(exc),
            "passed": 0,
            "total": total_tests,
            "details": [],
            "trace": [],
        }
    except Exception as exc:
        raw = f"{type(exc).__name__}: {exc}"
        callout = build_amber_callout(type(exc).__name__, raw, code)
        return {
            "ok": False,
            "level": "error",
            "callout": callout,
            "traceback": f"Traceback (most recent call last):\n  File \"<ram_sandbox>\"\n{raw}",
            "message": raw,
            "passed": 0,
            "total": total_tests,
            "details": [],
            "trace": [],
        }

    fn = env.get(task["function_name"])
    if not callable(fn):
        raw = f"NameError: function '{task['function_name']}' is not defined"
        callout = build_amber_callout("NameError", raw, code)
        return {
            "ok": False,
            "level": "error",
            "callout": callout,
            "traceback": raw,
            "message": raw,
            "passed": 0,
            "total": total_tests,
            "details": [],
            "trace": [],
        }

    all_tests = [{**t, "public": True} for t in task["public_tests"]] + [
        {**t, "public": False} for t in task["hidden_tests"]
    ]

    passed = 0
    details = []
    trace_lines = []
    first_callout = None
    first_tb = ""

    for idx, t in enumerate(all_tests):
        args = t["input"]
        expected = t["expected"]
        try:
            with time_limit(2):
                actual = fn(*args)
            ok, err_kind, note = check_result_match(actual, expected)
            if not ok and not first_callout and err_kind:
                first_callout = build_amber_callout(err_kind, note, code)
                first_tb = f"AssertionError on {task['function_name']}{args}: expected {expected!r}, got {actual!r}"
        except TimeoutException:
            actual = "Timed out"
            ok = False
            if not first_callout:
                first_callout = build_amber_callout("Timeout", "Loop exceeded 2s", code)
                first_tb = f"TimeoutError on {task['function_name']}{args}"
        except ZeroDivisionError as exc:
            actual = "ZeroDivisionError"
            ok = False
            if not first_callout:
                first_callout = build_amber_callout("ZeroDivisionError", str(exc), code)
                first_tb = f"Traceback (most recent call last):\n  Call: {task['function_name']}{args}\nZeroDivisionError: {exc}"
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
            ok = False
            if not first_callout:
                first_callout = build_amber_callout(type(exc).__name__, actual, code)
                first_tb = f"Traceback (most recent call last):\n  Call: {task['function_name']}{args}\n{actual}"

        if ok:
            passed += 1

        if idx < 2:
            trace_lines.append(
                f"Call {idx + 1}: {task['function_name']}{args} -> returned {actual!r} (expected {expected!r})"
            )

        details.append(
            {
                "Scope": "Example" if t["public"] else "Boundary Edge",
                "Input": str(args),
                "Expected": str(expected),
                "Actual": str(actual),
                "Result": "Pass" if ok else "Fail",
                "ok": ok,
                "public": t["public"],
            }
        )

    success = passed == total_tests
    if success:
        msg = "Prototype Output Verified in RAM: all examples and boundary edge cases passed."
        level = "correct"
    else:
        if not first_callout:
            failed = [d for d in details if not d["ok"]][0]
            first_callout = (
                f"Plain English: Output {failed['Actual']} did not match expected {failed['Expected']} on {failed['Input']}.",
                "Math-to-Code Mismatch: Check off-by-one loop bounds or marginal bracket subtraction.",
            )
            first_tb = f"TestMismatch on {task['function_name']}{failed['Input']}: expected {failed['Expected']}, got {failed['Actual']}"
        msg = f"{passed}/{total_tests} tests passed in RAM."
        level = "partial"

    return {
        "ok": success,
        "level": level,
        "callout": first_callout,
        "traceback": first_tb,
        "message": msg,
        "passed": passed,
        "total": total_tests,
        "details": details,
        "trace": trace_lines,
    }


# =========================================================
# BASE44 "AI STUDIO" SOCRATIC TUTOR RESPONSE GENERATOR (RAM-ONLY)
# =========================================================
def build_socratic_studio_reply(prompt_text: str, task: Dict[str, Any], code: str, mode: str, role: str) -> Dict[str, str]:
    """
    Generate a structured pedagogical reply matching the Base44 AI Studio format:
    clear paragraphs + bullet points, plain-English math-to-Python reasoning,
    NO full copy-paste code dump, ending with a concrete check-in question.
    """
    think_inputs = st.session_state.think_inputs.get(task["id"], "").strip()
    think_step = st.session_state.think_step.get(task["id"], "").strip()
    think_stop = st.session_state.think_stop.get(task["id"], "").strip()
    feedback = st.session_state.task_feedback.get(task["id"])
    lower_q = prompt_text.lower()

    has_todo_or_pass = ("TODO" in code) or bool(re.search(r"^\s*pass\s*$", code, re.M))
    has_return = "return " in code
    pub_case = task["public_tests"][0]["input"]
    edge_case = task["hidden_tests"][0]["input"]

    if "diagnose" in lower_q or "error" in lower_q or "logic" in lower_q:
        if feedback and feedback.get("callout"):
            l1, l2 = feedback["callout"]
            intro = (
                f"In <b>{html_lib.escape(mode)}</b> (supporting your <b>{html_lib.escape(role)}</b> lens), "
                f"your last sandbox execution surfaced a specific math-to-code mismatch rather than a syntax mystery."
            )
            bullets = [
                f"<b>Diagnostic signal:</b> {html_lib.escape(l1)}",
                f"<b>Structural root cause:</b> {html_lib.escape(l2)}",
                f"<b>Plan alignment:</b> Compare your editor update against your Think plan (<code>{html_lib.escape(think_step or task['simple_rule'])}</code>).",
            ]
            closing = (
                f"If you trace <code>{html_lib.escape(task['function_name'])}{html_lib.escape(str(edge_case))}</code> "
                f"step by step before hitting <code>return</code>, which exact line produces the unexpected state?"
            )
        elif has_todo_or_pass:
            intro = (
                f"Looking at your live editor for <code>{html_lib.escape(task['function_name'])}</code>, the function skeleton "
                f"is still waiting for your core state transition to replace the starter placeholder."
            )
            bullets = [
                f"<b>Inputs identified:</b> <code>{html_lib.escape(think_inputs or task['simulated_peer']['inputs'])}</code>.",
                f"<b>Target transition rule:</b> Translate <code>{html_lib.escape(task['simple_rule'])}</code> into Python control flow.",
                f"<b>Return contract:</b> Ensure every execution path ends with an explicit <code>return</code> value rather than <code>None</code>.",
            ]
            closing = (
                f"Before writing syntax, what value should <code>{html_lib.escape(task['function_name'])}{html_lib.escape(str(pub_case))}</code> "
                f"produce after the very first step?"
            )
        else:
            intro = (
                f"Your current editor code defines a complete execution path for <code>{html_lib.escape(task['function_name'])}</code> "
                f"with {'an explicit return statement' if has_return else 'a missing return path'}."
            )
            bullets = [
                f"<b>Loop / branch invariant:</b> Verify your step update matches <code>{html_lib.escape(task['simple_rule'])}</code>.",
                f"<b>Off-by-one check:</b> Confirm whether your first iteration starts at index <code>0</code> or <code>1</code>.",
                f"<b>Stopping condition:</b> Check your Think rule (<code>{html_lib.escape(think_stop or task['simulated_peer']['stopping_condition'])}</code>).",
            ]
            closing = (
                f"What happens when you test the boundary input <code>{html_lib.escape(str(edge_case))}</code>? Does your loop or guard handle it immediately?"
            )

    elif "boundary" in lower_q or "edge" in lower_q or "zero" in lower_q or "empty" in lower_q:
        intro = (
            f"Boundary cases are where mathematical notation and Python runtime behavior diverge most often in "
            f"<b>{html_lib.escape(task['short_title'])}</b>."
        )
        bullets = [
            f"<b>Critical edge test:</b> Consider what happens on <code>{html_lib.escape(task['function_name'])}{html_lib.escape(str(edge_case))}</code> and <code>{html_lib.escape(str(task['hidden_tests'][1]['input']))}</code>.",
            f"<b>Domain guard pitfall:</b> {html_lib.escape(task['watch_out'])}",
            "<b>Why automated tests catch this:</b> Hidden boundary cases run after public examples to verify zero-division safety and inclusive bounds (<code>&lt;=</code> vs <code>&lt;</code>).",
        ]
        closing = (
            f"What happens when one input is <code>0</code> or empty? Does your loop still run, or does a guard return early?"
        )

    else:
        hint_idx = st.session_state.cat_hint_cursor.get(task["id"], 0) % len(task["hints"])
        st.session_state.cat_hint_cursor[task["id"]] = hint_idx + 1
        intro = (
            f"Here is a scoped ZPD clue in <b>{html_lib.escape(mode)}</b> to bridge your mathematical reasoning "
            f"into Python without handing over the implementation:"
        )
        bullets = [
            f"<b>Key decomposition clue:</b> {html_lib.escape(task['hints'][hint_idx])}",
            f"<b>Plain-English step rule:</b> <code>{html_lib.escape(task['simple_rule'])}</code>",
            f"<b>Watch out for:</b> {html_lib.escape(task['watch_out'])}",
        ]
        closing = (
            f"If you trace <code>{html_lib.escape(str(pub_case))}</code> by hand using that clue, what is the exact value right before <code>return</code>?"
        )

    bullet_html = "".join(f"<li>{b}</li>" for b in bullets)
    body_html = (
        f"<p style='margin:0 0 0.55rem 0;'>{intro}</p>"
        f"<ul style='margin:0 0 0.55rem 1.15rem; padding:0;'>{bullet_html}</ul>"
        f"<p style='margin:0;'>{closing}</p>"
    )
    scope_note = (
        f"Scoped via {mode} ({role} lens) · Read current task spec, Think notes, and live editor buffer in RAM "
        f"with Socratic guard ON (full solution withheld)."
    )
    plain_copy = f"{intro}\n" + "\n".join(f"- {re.sub('<[^<]+?>', '', b)}" for b in bullets) + f"\n{re.sub('<[^<]+?>', '', closing)}"
    return {
        "html": body_html,
        "scope": scope_note,
        "plain": plain_copy,
    }


def submit_studio_prompt(task: Dict[str, Any], prompt_text: str) -> None:
    """Trigger the visible loading state and append a Socratic reply in volatile RAM."""
    cleaned = prompt_text.strip()
    if not cleaned:
        return
    st.session_state.cat_pending_prompt[task["id"]] = cleaned
    st.session_state.cat_is_thinking[task["id"]] = True


# =========================================================
# SESSION STATE MANAGEMENT (100% VOLATILE RAM)
# =========================================================
def init_session_state() -> None:
    defaults: Dict[str, Any] = {
        "show_overview": True,
        "stage": WORKFLOW_STAGES[0],
        "view_mode": "Student",
        "active_role": "Algorithm Designer",
        "selected_task_id": PROTOTYPE_TASKS[0]["id"],
        "code_buffers": {t["id"]: t["starter_code"] for t in PROTOTYPE_TASKS},
        "ace_rev": {t["id"]: 0 for t in PROTOTYPE_TASKS},
        "task_feedback": {},
        "completed_tasks": [],
        # Think stage structured inputs & GenAI unlock gate
        "think_inputs": {t["id"]: "" for t in PROTOTYPE_TASKS},
        "think_step": {t["id"]: "" for t in PROTOTYPE_TASKS},
        "think_stop": {t["id"]: "" for t in PROTOTYPE_TASKS},
        "think_submitted": {t["id"]: False for t in PROTOTYPE_TASKS},
        "srl_contract_ack": False,
        "think_timer_start": None,
        # Standing Orange Cat AI Agent / AI Studio state
        "cat_agent_open": False,
        "agent_mode": "ChatGPT Logic Mode (5.4)",
        "cat_responses": {t["id"]: [] for t in PROTOTYPE_TASKS},
        "cat_hint_cursor": {t["id"]: 0 for t in PROTOTYPE_TASKS},
        "cat_is_thinking": {t["id"]: False for t in PROTOTYPE_TASKS},
        "cat_pending_prompt": {t["id"]: "" for t in PROTOTYPE_TASKS},
        "cat_show_scope": {t["id"]: False for t in PROTOTYPE_TASKS},
        "cat_copied_notice": {t["id"]: False for t in PROTOTYPE_TASKS},
        # Audit & Reflect state
        "audit_checks": {
            "zero_index": False,
            "loop_boundary": False,
            "no_unverified_ai": False,
        },
        "audit_verified_line": 1,
        "reflect_habit": {t["id"]: "" for t in PROTOTYPE_TASKS},
        # Instructor view simulated controls (RAM-only)
        "sim_lock_pair": False,
        "sim_lock_genai": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_ram_session() -> None:
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_session_state()


# =========================================================
# GLOBAL HIGH-CONTRAST THEME CSS (STRICT DARK/LIGHT ISOLATION)
# =========================================================
def inject_global_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        /* =========================================================
           1. DARK WORKSPACE CANVAS (#080c16) -> CRISP LIGHT TEXT (#f8fafc)
           ========================================================= */
        .stApp {
            background: radial-gradient(circle at 18% 8%, #12192c 0%, #090e1a 55%, #060911 100%) !important;
            color: #f8fafc !important;
            font-family: "Plus Jakarta Sans", "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
        }
        .block-container {
            padding-top: 2.9rem !important;
            padding-bottom: 1.5rem !important;
            max-width: 1440px !important;
        }

        /* Dark-canvas text & widget labels */
        [data-testid="stAppViewContainer"] .stMarkdown p,
        [data-testid="stAppViewContainer"] .stMarkdown li,
        [data-testid="stAppViewContainer"] .stMarkdown h1,
        [data-testid="stAppViewContainer"] .stMarkdown h2,
        [data-testid="stAppViewContainer"] .stMarkdown h3,
        [data-testid="stAppViewContainer"] .stMarkdown h4,
        [data-testid="stAppViewContainer"] label,
        [data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"] p,
        [data-testid="stAppViewContainer"] [data-testid="stCheckbox"] label span,
        [data-testid="stAppViewContainer"] [data-testid="stRadio"] label span {
            color: #f8fafc !important;
            font-size: 1rem;
            line-height: 1.6;
        }
        [data-testid="stAppViewContainer"] .stCaption,
        [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] p {
            color: #cbd5e1 !important;
            font-size: 0.9rem !important;
            line-height: 1.5 !important;
        }
        /* Inline `code` on dark canvas */
        [data-testid="stAppViewContainer"] p code,
        [data-testid="stAppViewContainer"] li code {
            background-color: #1e293b !important;
            color: #7dd3fc !important;
            border: 1px solid #334155 !important;
            padding: 0.12rem 0.38rem !important;
            border-radius: 5px !important;
            font-family: "JetBrains Mono", monospace !important;
            font-size: 0.85rem !important;
        }

        /* Top Zero-Data Ethics Status Bar */
        .ethics-top-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            padding: 0.55rem 1.1rem;
            border-radius: 999px;
            background: #064e3b !important;
            border: 1px solid #34d399 !important;
            color: #ecfdf5 !important;
            font-size: 0.84rem;
            font-weight: 700;
            margin-bottom: 0.85rem;
        }
        .ethics-top-bar span {
            color: #ecfdf5 !important;
        }
        .ethics-pill {
            padding: 0.18rem 0.7rem;
            border-radius: 999px;
            background: #022c22 !important;
            border: 1px solid #6ee7b7 !important;
            color: #a7f3d0 !important;
            font-size: 0.73rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
        }

        /* Header & Display Typography */
        .header-strip {
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
            margin-bottom: 0.8rem;
        }
        .lab-main-title {
            font-family: "Plus Jakarta Sans", "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
            font-size: clamp(2.9rem, 3.9vw, 3.45rem) !important;
            font-weight: 800 !important;
            color: #ffffff !important;
            margin: 0 0 0.25rem 0 !important;
            line-height: 1.05 !important;
            letter-spacing: -0.03em !important;
        }
        .lab-title-gradient {
            background: linear-gradient(90deg, #60a5fa 0%, #818cf8 50%, #67e8f9 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .lab-sub-caption {
            font-size: 1.02rem;
            font-weight: 500;
            color: #cbd5e1 !important;
            margin: 0;
            line-height: 1.5;
        }
        .proto-badge {
            display: inline-block;
            padding: 0.28rem 0.82rem;
            border-radius: 999px;
            background: #172554 !important;
            border: 1.5px solid #60a5fa !important;
            color: #dbeafe !important;
            font-size: 0.76rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
        }

        /* =========================================================
           ULTRA-CLEAR 15-SECOND HOME / OVERVIEW HERO & CARDS
           ========================================================= */
        .b44-fast-hero {
            background: linear-gradient(145deg, #10182b 0%, #0b1120 100%);
            border: 1.5px solid #2b3a55;
            border-radius: 22px;
            padding: 1.55rem 1.8rem;
            margin-bottom: 1.05rem;
            box-shadow: 0 20px 46px rgba(2, 6, 23, 0.58);
        }
        .b44-eyebrow {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.11em;
            text-transform: uppercase;
            color: #7dd3fc !important;
            margin-bottom: 0.35rem;
        }
        .b44-hero-headline {
            font-size: clamp(1.85rem, 2.7vw, 2.35rem) !important;
            font-weight: 800 !important;
            color: #ffffff !important;
            letter-spacing: -0.025em;
            line-height: 1.15;
            margin: 0 0 0.55rem 0;
        }
        .b44-hero-one-liner {
            font-size: 1.08rem;
            color: #e2e8f0 !important;
            line-height: 1.55;
            margin: 0 0 0.85rem 0;
            max-width: 920px;
        }
        .b44-quick-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }
        .b44-qpill {
            padding: 0.28rem 0.75rem;
            border-radius: 999px;
            background: #172554;
            border: 1px solid #3b82f6;
            color: #dbeafe !important;
            font-family: "JetBrains Mono", monospace;
            font-size: 0.78rem;
            font-weight: 700;
        }

        /* OVERSIZED HERO TRANSITION BUTTONS */
        .hero-cta-zone .stButton > button[kind="primary"] {
            min-height: 4.15rem !important;
            font-size: 1.28rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.01em !important;
            border-radius: 16px !important;
            background: linear-gradient(90deg, #2563eb 0%, #4f46e5 50%, #06b6d4 100%) !important;
            border: 2px solid #93c5fd !important;
            color: #ffffff !important;
            box-shadow: 0 12px 32px rgba(37, 99, 235, 0.55), 0 0 0 3px rgba(59, 130, 246, 0.18) !important;
        }
        .hero-cta-zone .stButton > button[kind="primary"]:hover {
            transform: translateY(-3px) scale(1.015) !important;
            background: linear-gradient(90deg, #1d4ed8 0%, #4338ca 50%, #0891b2 100%) !important;
            border-color: #ffffff !important;
            box-shadow: 0 16px 38px rgba(6, 182, 212, 0.6) !important;
        }
        .hero-secondary-link {
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 4.15rem;
            padding: 0.75rem 1.2rem;
            border-radius: 16px;
            background: #1e293b !important;
            border: 2px solid #60a5fa !important;
            color: #ffffff !important;
            font-size: 1.12rem;
            font-weight: 800;
            text-decoration: none !important;
            box-shadow: 0 8px 22px rgba(15, 23, 42, 0.45);
            transition: transform 0.2s ease, background-color 0.2s ease, border-color 0.2s ease;
        }
        .hero-secondary-link:hover {
            transform: translateY(-3px);
            background: #283548 !important;
            border-color: #67e8f9 !important;
            color: #ffffff !important;
        }

        .b44-section-title {
            font-size: clamp(1.55rem, 2.2vw, 1.95rem) !important;
            font-weight: 800 !important;
            color: #ffffff !important;
            letter-spacing: -0.02em;
            line-height: 1.18;
            margin: 0 0 0.35rem 0;
        }
        .b44-section-sub {
            font-size: 1rem;
            color: #cbd5e1 !important;
            line-height: 1.55;
            margin: 0;
        }
        .b44-move-card {
            background: #111827 !important;
            border: 1.5px solid #2c3b54 !important;
            border-radius: 16px;
            padding: 1.25rem 1.3rem;
            height: 100%;
            box-shadow: 0 10px 26px rgba(2, 6, 23, 0.42);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .b44-move-card:hover {
            transform: translateY(-2px);
            border-color: #60a5fa !important;
        }
        .b44-move-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.85rem;
        }
        .b44-move-icon {
            width: 38px;
            height: 38px;
            border-radius: 10px;
            background: #172554;
            border: 1px solid #3b82f6;
            color: #93c5fd !important;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: "JetBrains Mono", monospace;
            font-size: 0.95rem;
            font-weight: 800;
        }
        .b44-move-step {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.8rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            color: #7dd3fc !important;
        }
        .b44-move-heading {
            font-size: 1.18rem;
            font-weight: 800;
            color: #ffffff !important;
            margin-bottom: 0.4rem;
        }
        .b44-move-body {
            font-size: 0.97rem;
            color: #cbd5e1 !important;
            line-height: 1.52;
        }
        .b44-chip-strip {
            background: #0f1624 !important;
            border: 1px solid #263147 !important;
            border-radius: 16px;
            padding: 0.95rem 1.2rem;
            margin: 0.95rem 0 1.2rem 0;
        }
        .b44-chip-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 0.55rem;
        }
        .b44-chip {
            display: inline-block;
            padding: 0.28rem 0.72rem;
            border-radius: 999px;
            background: #172033 !important;
            border: 1px solid #3b4b66 !important;
            color: #e2e8f0 !important;
            font-family: "JetBrains Mono", monospace;
            font-size: 0.8rem;
            font-weight: 600;
            margin: 0.2rem 0.35rem 0.2rem 0;
        }
        .b44-problem-quote {
            font-size: clamp(1.65rem, 2.4vw, 2.1rem);
            font-weight: 800;
            color: #ffffff !important;
            line-height: 1.15;
            letter-spacing: -0.02em;
            margin: 0.35rem 0 0.75rem 0;
        }
        .b44-stuck-box {
            background: #111827 !important;
            border: 1px solid #2c3a52 !important;
            border-left: 4px solid #38bdf8 !important;
            border-radius: 14px;
            padding: 0.95rem 1.1rem;
            margin-top: 0.85rem;
        }
        .b44-spec-panel {
            background: #111827 !important;
            border: 1px solid #293548 !important;
            border-radius: 18px;
            padding: 1.1rem 1.2rem;
        }
        .b44-tri-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 10px;
            padding-bottom: 0.85rem;
            border-bottom: 1px solid #263147;
            margin-bottom: 0.8rem;
        }
        .b44-tri-cell {
            background: #0d1320;
            border: 1px solid #222d42;
            border-radius: 12px;
            padding: 0.72rem 0.82rem;
        }
        .b44-tri-label {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.71rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #7dd3fc !important;
            margin-bottom: 0.28rem;
        }
        .b44-tri-val {
            font-size: 0.92rem;
            font-weight: 600;
            color: #f8fafc !important;
            line-height: 1.38;
        }
        .b44-ex-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            background: #0d1320;
            border: 1px solid #222d42;
            border-radius: 10px;
            padding: 0.52rem 0.82rem;
            margin-bottom: 0.42rem;
            font-family: "JetBrains Mono", monospace;
            font-size: 0.84rem;
        }
        .b44-ex-call {
            color: #f8fafc !important;
            font-weight: 600;
        }
        .b44-ex-res {
            color: #67e8f9 !important;
            font-weight: 700;
        }
        .b44-ex-note {
            color: #94a3b8 !important;
            font-weight: 400;
        }

        /* =========================================================
           TOP 5-STAGE RAIL (MUCH LARGER, VIVID, NEVER TRUNCATED)
           ========================================================= */
        .stage-rail-wrap {
            background: #111827 !important;
            border: 1.5px solid #3b4c6b !important;
            border-radius: 18px;
            padding: 0.7rem 0.9rem;
            margin-bottom: 0.9rem;
            box-shadow: 0 12px 28px rgba(2, 6, 23, 0.5);
        }
        .rail-helper-label {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #7dd3fc !important;
            margin-bottom: 0.28rem;
        }
        /* Oversized, vivid, full-label stage buttons inside the rail */
        .stage-rail-wrap .stButton > button {
            min-height: 3.35rem !important;
            padding: 0.55rem 0.5rem !important;
            font-size: 1.03rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.01em !important;
            white-space: nowrap !important;
            border-radius: 14px !important;
        }
        .stage-rail-wrap .stButton > button[kind="secondary"] {
            background: linear-gradient(180deg, #1e293b 0%, #172033 100%) !important;
            border: 2px solid #4f6488 !important;
            color: #f8fafc !important;
        }
        .stage-rail-wrap .stButton > button[kind="secondary"]:hover {
            background: linear-gradient(180deg, #27364f 0%, #1e293b 100%) !important;
            border-color: #67e8f9 !important;
            color: #ffffff !important;
            box-shadow: 0 8px 20px rgba(56, 189, 248, 0.3) !important;
        }
        .stage-rail-wrap .stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #2563eb 0%, #4f46e5 52%, #06b6d4 100%) !important;
            border: 2px solid #bae6fd !important;
            color: #ffffff !important;
            box-shadow: 0 8px 24px rgba(37, 99, 235, 0.6) !important;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #111827 !important;
            border: 1px solid #334155 !important;
            border-radius: 16px !important;
        }

        /* =========================================================
           2. DARK CALLOUT BOXES ON MAIN CANVAS (#0f172a -> #f8fafc)
           ========================================================= */
        .rule-callout-navy {
            background: #0f172a !important;
            border: 1px solid #38bdf8 !important;
            border-left: 4px solid #38bdf8 !important;
            border-radius: 12px !important;
            padding: 0.85rem 1rem !important;
            margin: 0.65rem 0 0.75rem 0 !important;
            box-shadow: 0 6px 18px rgba(2, 6, 23, 0.45) !important;
            color: #f8fafc !important;
            font-size: 0.94rem !important;
            line-height: 1.55 !important;
        }
        .rule-callout-navy p,
        .rule-callout-navy span,
        .rule-callout-navy div {
            color: #f8fafc !important;
        }
        .rule-callout-navy b {
            color: #7dd3fc !important;
        }
        .rule-callout-navy code {
            background: #1e293b !important;
            color: #e0f2fe !important;
            border: 1px solid #475569 !important;
            padding: 0.14rem 0.42rem !important;
            border-radius: 6px !important;
            font-family: "JetBrains Mono", monospace !important;
            font-size: 0.84rem !important;
        }

        /* =========================================================
           3. LIGHT CARDS & TABLES (#ffffff / #fffbeb -> #0f172a DARK TEXT)
           ========================================================= */
        .scaffold-card {
            background: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 14px !important;
            padding: 0.9rem 1.05rem !important;
            margin-bottom: 0.65rem !important;
            box-shadow: 0 4px 12px rgba(2, 6, 23, 0.22) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
        }
        .scaffold-card p,
        .scaffold-card div,
        .scaffold-card span,
        .scaffold-card b,
        .scaffold-card strong {
            color: #0f172a !important;
            line-height: 1.5 !important;
        }
        .scaffold-card code {
            background: #f1f5f9 !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            padding: 0.1rem 0.34rem !important;
            border-radius: 4px !important;
            font-family: "JetBrains Mono", monospace !important;
        }
        .scaffold-card:hover {
            transform: translateY(-2px);
            border-color: #60a5fa !important;
            box-shadow: 0 10px 22px rgba(59, 130, 246, 0.24) !important;
        }
        .scaffold-card-amber {
            background: #fffbeb !important;
            color: #78350f !important;
            border: 1px solid #f59e0b !important;
            border-left: 4px solid #d97706 !important;
            border-radius: 14px !important;
            padding: 0.85rem 1rem !important;
            margin-bottom: 0.65rem !important;
        }
        .scaffold-card-amber p,
        .scaffold-card-amber div,
        .scaffold-card-amber span,
        .scaffold-card-amber b {
            color: #78350f !important;
        }
        .mismatch-tag {
            display: inline-block;
            padding: 0.16rem 0.58rem;
            border-radius: 999px;
            background: #fef3c7 !important;
            border: 1px solid #f59e0b !important;
            color: #78350f !important;
            font-size: 0.74rem;
            font-weight: 700;
            margin-right: 0.35rem;
            margin-top: 0.25rem;
        }

        /* Light Tables -> Dark Text */
        table, [data-testid="stTable"] table {
            width: 100% !important;
            background-color: #ffffff !important;
            color: #0f172a !important;
            border-collapse: collapse !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 10px !important;
            overflow: hidden !important;
        }
        th, [data-testid="stTable"] th {
            background-color: #e2e8f0 !important;
            color: #0f172a !important;
            font-weight: 800 !important;
            border: 1px solid #cbd5e1 !important;
            padding: 0.48rem 0.7rem !important;
            text-align: left !important;
        }
        td, [data-testid="stTable"] td {
            background-color: #ffffff !important;
            color: #111827 !important;
            border: 1px solid #e2e8f0 !important;
            padding: 0.48rem 0.7rem !important;
        }

        /* =========================================================
           4. DARK EXPANDERS (#0f172a / #111827 -> #f8fafc LIGHT TEXT)
           ========================================================= */
        [data-testid="stExpander"],
        [data-testid="stExpander"] details {
            background-color: #0f172a !important;
            border: 1px solid #334155 !important;
            border-radius: 12px !important;
            color: #f8fafc !important;
        }
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] details > summary {
            background-color: #111827 !important;
            color: #f8fafc !important;
            font-weight: 700 !important;
            border-radius: 12px !important;
        }
        [data-testid="stExpander"] summary:hover,
        [data-testid="stExpander"] details > summary:hover {
            background-color: #1e293b !important;
            color: #ffffff !important;
        }
        [data-testid="stExpander"] summary p,
        [data-testid="stExpander"] summary span,
        [data-testid="stExpander"] summary svg {
            color: #f8fafc !important;
            fill: #f8fafc !important;
        }
        [data-testid="stExpander"] details > div,
        [data-testid="stExpanderDetails"] {
            background-color: #0f172a !important;
            color: #f8fafc !important;
            border-top: 1px solid #334155 !important;
        }
        [data-testid="stExpander"] p,
        [data-testid="stExpander"] li,
        [data-testid="stExpander"] span,
        [data-testid="stExpander"] strong,
        [data-testid="stExpander"] b,
        [data-testid="stExpander"] [data-testid="stCaptionContainer"] p {
            color: #e5e7eb !important;
            font-size: 0.94rem !important;
            line-height: 1.58 !important;
        }
        [data-testid="stExpander"] code {
            background-color: #1e293b !important;
            color: #7dd3fc !important;
            border: 1px solid #334155 !important;
        }
        [data-testid="stExpander"] .katex,
        [data-testid="stExpander"] .katex * {
            color: #f8fafc !important;
        }

        /* =========================================================
           5. DARK CODE BLOCKS (st.code / pre) EVERYWHERE (#111827 -> #f8fafc)
           ========================================================= */
        [data-testid="stCode"],
        [data-testid="stCodeBlock"],
        pre {
            background-color: #111827 !important;
            color: #f8fafc !important;
            border: 1px solid #334155 !important;
            border-radius: 10px !important;
        }
        [data-testid="stCode"] pre,
        [data-testid="stCode"] code,
        [data-testid="stCode"] span,
        [data-testid="stCodeBlock"] pre,
        [data-testid="stCodeBlock"] code,
        [data-testid="stCodeBlock"] span,
        pre code,
        pre span {
            background-color: transparent !important;
            color: #f8fafc !important;
            font-family: "JetBrains Mono", "Fira Code", Consolas, monospace !important;
        }

        /* =========================================================
           6. LIGHT POPOVER DRAWER (#ffffff -> #0f172a DARK TEXT + HIGH-CONTRAST BUTTON)
           ========================================================= */
        [data-testid="stPopoverBody"] {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
        }
        [data-testid="stPopoverBody"] p,
        [data-testid="stPopoverBody"] h4,
        [data-testid="stPopoverBody"] span,
        [data-testid="stPopoverBody"] strong,
        [data-testid="stPopoverBody"] [data-testid="stCaptionContainer"] p {
            color: #0f172a !important;
        }
        [data-testid="stPopoverBody"] .katex,
        [data-testid="stPopoverBody"] .katex * {
            color: #0f172a !important;
        }
        [data-testid="stPopoverBody"] pre,
        [data-testid="stPopoverBody"] pre code,
        [data-testid="stPopoverBody"] pre span {
            background-color: #111827 !important;
            color: #f8fafc !important;
        }
        [data-testid="stPopoverBody"] .stButton > button {
            min-height: 2.85rem !important;
            font-size: 0.96rem !important;
            background: linear-gradient(90deg, #1d4ed8 0%, #2563eb 100%) !important;
            color: #ffffff !important;
            border: 1.5px solid #1e40af !important;
        }
        [data-testid="stPopoverBody"] .stButton > button p,
        [data-testid="stPopoverBody"] .stButton > button span {
            color: #ffffff !important;
        }
        [data-testid="stPopoverBody"] .stButton > button:hover {
            background: linear-gradient(90deg, #1e40af 0%, #1d4ed8 100%) !important;
            color: #ffffff !important;
        }

        /* =========================================================
           7. MODAL DIALOG (#ffffff LIGHT SURFACE + #111827 DARK CODE/PROMPT)
           ========================================================= */
        [data-testid="stDialog"] [role="dialog"],
        div[role="dialog"] {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            box-shadow: 0 24px 56px rgba(2, 6, 23, 0.55) !important;
        }
        [data-testid="stDialog"] [role="dialog"] h1,
        [data-testid="stDialog"] [role="dialog"] h2,
        [data-testid="stDialog"] [role="dialog"] h3,
        [data-testid="stDialog"] [role="dialog"] h4,
        [data-testid="stDialog"] [role="dialog"] p,
        [data-testid="stDialog"] [role="dialog"] li,
        [data-testid="stDialog"] [role="dialog"] label,
        [data-testid="stDialog"] [role="dialog"] strong,
        div[role="dialog"] h1,
        div[role="dialog"] h2,
        div[role="dialog"] h3,
        div[role="dialog"] p,
        div[role="dialog"] strong {
            color: #0f172a !important;
        }
        [data-testid="stDialog"] [data-testid="stCaptionContainer"] p,
        div[role="dialog"] [data-testid="stCaptionContainer"] p {
            color: #334155 !important;
            font-weight: 700 !important;
        }
        [data-testid="stDialog"] p code,
        [data-testid="stDialog"] li code,
        div[role="dialog"] p code {
            background-color: #f1f5f9 !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            padding: 0.1rem 0.38rem !important;
            border-radius: 5px !important;
            font-family: "JetBrains Mono", monospace !important;
            font-size: 0.84rem !important;
        }
        .dialog-math-box {
            background-color: #f8fafc !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 10px !important;
            padding: 0.75rem 0.9rem !important;
            color: #0f172a !important;
            margin-top: 0.25rem !important;
        }
        [data-testid="stDialog"] .katex,
        [data-testid="stDialog"] .katex *,
        div[role="dialog"] .katex,
        div[role="dialog"] .katex * {
            color: #0f172a !important;
        }
        [data-testid="stDialog"] [data-testid="stCode"],
        [data-testid="stDialog"] pre,
        div[role="dialog"] [data-testid="stCode"],
        div[role="dialog"] pre {
            background-color: #111827 !important;
            color: #f8fafc !important;
            border: 1px solid #334155 !important;
            border-radius: 10px !important;
            padding: 0.75rem 0.9rem !important;
            font-family: "JetBrains Mono", "Fira Code", Consolas, monospace !important;
        }
        [data-testid="stDialog"] pre code,
        [data-testid="stDialog"] pre span,
        div[role="dialog"] pre code,
        div[role="dialog"] pre span {
            background-color: transparent !important;
            color: #f8fafc !important;
            font-family: "JetBrains Mono", "Fira Code", Consolas, monospace !important;
            font-size: 0.83rem !important;
            line-height: 1.5 !important;
        }
        .dialog-prompt-box {
            background-color: #0f172a !important;
            border: 1px solid #334155 !important;
            border-left: 4px solid #38bdf8 !important;
            border-radius: 10px !important;
            padding: 0.85rem 1rem !important;
            margin-top: 0.75rem !important;
            color: #f8fafc !important;
            font-size: 0.9rem !important;
            line-height: 1.5 !important;
        }
        .dialog-prompt-box p,
        .dialog-prompt-box span,
        .dialog-prompt-box div {
            color: #f8fafc !important;
        }
        .dialog-prompt-box b,
        .dialog-prompt-box strong {
            color: #7dd3fc !important;
        }
        .dialog-prompt-box code {
            background-color: #1e293b !important;
            color: #e0f2fe !important;
            border: 1px solid #475569 !important;
            padding: 0.1rem 0.36rem !important;
            border-radius: 5px !important;
            font-family: "JetBrains Mono", monospace !important;
        }
        [data-testid="stDialog"] button,
        div[role="dialog"] button {
            background-color: #f1f5f9 !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
        }
        [data-testid="stDialog"] button svg,
        div[role="dialog"] button svg {
            color: #0f172a !important;
            fill: #0f172a !important;
        }
        [data-testid="stDialog"] button:hover,
        div[role="dialog"] button:hover {
            background-color: #e2e8f0 !important;
            color: #0f172a !important;
            border-color: #94a3b8 !important;
        }

        /* =========================================================
           8. LIGHT ALERTS, INPUTS & SELECTBOXES (#ffffff -> #0f172a)
           ========================================================= */
        [data-testid="stAlert"] {
            background-color: #f8fafc !important;
            border: 1px solid #93c5fd !important;
        }
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] code {
            color: #0f172a !important;
        }

        input,
        textarea,
        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea,
        [data-baseweb="select"] > div {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #94a3b8 !important;
        }
        [data-baseweb="select"] span,
        [data-baseweb="select"] div,
        [data-baseweb="select"] svg {
            color: #0f172a !important;
            fill: #0f172a !important;
        }
        input::placeholder,
        textarea::placeholder {
            color: #64748b !important;
            opacity: 1 !important;
        }
        ul[role="listbox"],
        ul[role="listbox"] li,
        ul[role="listbox"] span {
            background-color: #ffffff !important;
            color: #0f172a !important;
        }
        ul[role="listbox"] li:hover {
            background-color: #e2e8f0 !important;
            color: #0f172a !important;
        }

        /* =========================================================
           9. ALL MAIN APP BUTTONS (ENLARGED, VIVID & HIGH-CONTRAST)
           ========================================================= */
        .stButton > button,
        [data-testid="stExpander"] .stButton > button,
        [data-testid="stPopover"] > button,
        [data-testid="stFormSubmitButton"] > button {
            min-height: 3.1rem !important;
            padding: 0.55rem 0.9rem !important;
            border-radius: 12px !important;
            font-size: 1.02rem !important;
            font-weight: 800 !important;
            background: linear-gradient(180deg, #25344d 0%, #1a2538 100%) !important;
            color: #ffffff !important;
            border: 1.5px solid #5b7299 !important;
            box-shadow: 0 4px 12px rgba(2, 6, 23, 0.35) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease, background 0.2s ease !important;
        }
        .stButton > button p,
        .stButton > button span,
        [data-testid="stExpander"] .stButton > button p,
        [data-testid="stExpander"] .stButton > button span,
        [data-testid="stPopover"] > button p,
        [data-testid="stPopover"] > button span,
        [data-testid="stFormSubmitButton"] > button p,
        [data-testid="stFormSubmitButton"] > button span {
            color: #ffffff !important;
            font-size: 1.02rem !important;
            font-weight: 800 !important;
        }
        .stButton > button:hover,
        .stButton > button:focus,
        [data-testid="stExpander"] .stButton > button:hover,
        [data-testid="stPopover"] > button:hover,
        [data-testid="stFormSubmitButton"] > button:hover {
            transform: translateY(-2px) scale(1.01) !important;
            box-shadow: 0 10px 24px rgba(56, 189, 248, 0.34) !important;
            background: linear-gradient(180deg, #314566 0%, #223047 100%) !important;
            border-color: #67e8f9 !important;
            color: #ffffff !important;
        }
        .stButton > button:hover p,
        .stButton > button:hover span,
        .stButton > button:focus p,
        .stButton > button:focus span,
        [data-testid="stExpander"] .stButton > button:hover p,
        [data-testid="stPopover"] > button:hover p,
        [data-testid="stPopover"] > button:hover span,
        [data-testid="stFormSubmitButton"] > button:hover p {
            color: #ffffff !important;
        }
        .stButton > button:active,
        [data-testid="stPopover"] > button:active {
            background-color: #0f172a !important;
            color: #ffffff !important;
        }
        .stButton > button:disabled {
            background-color: #334155 !important;
            color: #cbd5e1 !important;
            border-color: #475569 !important;
            opacity: 0.85 !important;
        }
        .stButton > button:disabled p,
        .stButton > button:disabled span {
            color: #cbd5e1 !important;
        }

        /* Primary Vivid Gradient Button (#2563eb -> #4f46e5 -> #0891b2) */
        .stButton > button[kind="primary"],
        [data-testid="stFormSubmitButton"] > button[kind="primary"] {
            background: linear-gradient(90deg, #2563eb 0%, #4f46e5 55%, #0891b2 100%) !important;
            border: 2px solid #93c5fd !important;
            color: #ffffff !important;
            box-shadow: 0 8px 22px rgba(37, 99, 235, 0.45) !important;
        }
        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] span,
        [data-testid="stFormSubmitButton"] > button[kind="primary"] p {
            color: #ffffff !important;
        }
        .stButton > button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
            background: linear-gradient(90deg, #1d4ed8 0%, #4338ca 55%, #0e7490 100%) !important;
            border-color: #ffffff !important;
            color: #ffffff !important;
            box-shadow: 0 12px 28px rgba(6, 182, 212, 0.52) !important;
        }

        /* =========================================================
           10. BASE44 "AI STUDIO" EXPANDED ORANGE CAT AGENT UI (DARK -> LIGHT)
           ========================================================= */
        .ai-studio-header {
            background: #131826 !important;
            border: 1px solid #2a3346 !important;
            border-radius: 14px 14px 0 0;
            padding: 0.65rem 0.85rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .ai-studio-title-wrap {
            display: flex;
            align-items: center;
            gap: 9px;
        }
        .ai-studio-sparkle {
            width: 28px;
            height: 28px;
            border-radius: 8px;
            background: rgba(129, 140, 248, 0.18);
            border: 1px solid rgba(129, 140, 248, 0.45);
            color: #c7d2fe !important;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.95rem;
        }
        .ai-studio-title {
            font-size: 0.98rem;
            font-weight: 800;
            color: #f8fafc !important;
            line-height: 1.1;
        }
        .ai-studio-sub {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.66rem;
            font-weight: 700;
            color: #cbd5e1 !important;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-top: 2px;
        }
        .socratic-guard-pill {
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 0.18rem 0.58rem;
            border-radius: 999px;
            background: #064e3b !important;
            border: 1px solid #34d399 !important;
            color: #a7f3d0 !important;
            font-family: "JetBrains Mono", monospace;
            font-size: 0.69rem;
            font-weight: 700;
        }
        .session-counter-pill {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.69rem;
            color: #f1f5f9 !important;
            background: #1e293b !important;
            border: 1px solid #475569 !important;
            padding: 0.18rem 0.55rem;
            border-radius: 8px;
        }
        .ai-studio-welcome {
            background: #151b2b !important;
            border: 1px solid #334155 !important;
            border-radius: 14px;
            padding: 0.85rem 0.95rem;
            color: #f1f5f9 !important;
            font-size: 0.88rem;
            line-height: 1.5;
            margin-bottom: 0.55rem;
        }
        .ai-studio-thinking {
            background: #151b2b !important;
            border: 1px solid #475569 !important;
            border-radius: 12px;
            padding: 0.7rem 0.9rem;
            display: flex;
            align-items: center;
            gap: 10px;
            color: #f8fafc !important;
            font-size: 0.84rem;
            font-weight: 600;
            margin: 0.55rem 0;
        }
        .ai-studio-thinking span {
            color: #f8fafc !important;
        }
        .ai-studio-spinner {
            width: 15px;
            height: 15px;
            border: 2px solid #475569;
            border-top-color: #67e8f9;
            border-radius: 50%;
            animation: studioSpin 0.85s linear infinite;
            flex-shrink: 0;
        }
        @keyframes studioSpin {
            to { transform: rotate(360deg); }
        }
        .ai-user-bubble {
            background: #1e293b !important;
            border: 1px solid #475569 !important;
            border-radius: 12px 12px 4px 12px;
            padding: 0.5rem 0.8rem;
            color: #f8fafc !important;
            font-size: 0.85rem;
            font-weight: 600;
            margin: 0.45rem 0;
            text-align: right;
        }
        .ai-tutor-card {
            background: #141a29 !important;
            border: 1px solid #334155 !important;
            border-radius: 14px;
            padding: 0.85rem 0.95rem;
            margin: 0.45rem 0;
            color: #f8fafc !important;
        }
        .ai-tutor-card-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.5rem;
            padding-bottom: 0.35rem;
            border-bottom: 1px solid #263045;
        }
        .ai-tutor-label {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.68rem;
            font-weight: 800;
            color: #a5b4fc !important;
            letter-spacing: 0.06em;
            text-transform: uppercase;
        }
        .ai-tutor-guard-tag {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.66rem;
            color: #6ee7b7 !important;
        }
        .ai-tutor-body,
        .ai-tutor-body p,
        .ai-tutor-body li {
            color: #f1f5f9 !important;
            font-size: 0.86rem !important;
            line-height: 1.54 !important;
        }
        .ai-tutor-body b {
            color: #ffffff !important;
        }
        .ai-tutor-body code {
            background: #1e293b !important;
            color: #67e8f9 !important;
            border: 1px solid #334155 !important;
            padding: 0.08rem 0.32rem !important;
            border-radius: 4px !important;
            font-family: "JetBrains Mono", monospace !important;
            font-size: 0.8rem !important;
        }
        .ai-studio-input-hint {
            display: flex;
            justify-content: space-between;
            font-size: 0.71rem;
            color: #cbd5e1 !important;
            margin-top: 0.25rem;
        }
        .ai-studio-input-hint span {
            color: #cbd5e1 !important;
        }

        /* =========================================================
           11. REALISTIC VS CODE EDITOR SHELL + ACE SYNTAX EDITOR
           ========================================================= */
        .vscode-window-shell {
            background: #1e1e1e !important;
            border: 1px solid #333333 !important;
            border-bottom: none !important;
            border-radius: 12px 12px 0 0;
            overflow: hidden;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
        }
        .vscode-titlebar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #181818 !important;
            border-bottom: 1px solid #2b2b2b;
            padding: 0.34rem 0.75rem;
            font-size: 0.75rem;
            color: #e5e7eb !important;
        }
        .vscode-titlebar span {
            color: #e5e7eb !important;
        }
        .vscode-traffic {
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }
        .vscode-dot {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            display: inline-block;
        }
        .vscode-win-controls {
            display: inline-flex;
            gap: 10px;
            color: #cbd5e1 !important;
            font-family: monospace;
            font-size: 0.76rem;
        }
        .vscode-menubar {
            display: flex;
            align-items: center;
            gap: 14px;
            background: #181818 !important;
            border-bottom: 1px solid #2b2b2b;
            padding: 0.22rem 0.85rem;
            font-size: 0.73rem;
            color: #d1d5db !important;
        }
        .vscode-menubar span {
            color: #d1d5db !important;
        }
        .vscode-tabbar-strip {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #181818 !important;
            border: 1px solid #333333 !important;
            border-top: none !important;
            border-bottom: 1px solid #2b2b2b !important;
            padding-right: 0.5rem;
            font-size: 0.76rem;
        }
        .vscode-tab-active {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            background: #1e1e1e !important;
            border-top: 2px solid #3794ff;
            border-right: 1px solid #2b2b2b;
            padding: 0.42rem 0.85rem;
            color: #ffffff !important;
            font-weight: 600;
        }
        .vscode-tab-active span {
            color: #ffffff !important;
        }
        .py-badge-icon {
            display: inline-block;
            padding: 0.05rem 0.3rem;
            border-radius: 3px;
            background: #3776ab !important;
            color: #ffd43b !important;
            font-family: "JetBrains Mono", monospace;
            font-size: 0.65rem;
            font-weight: 800;
        }
        .vscode-unsaved-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #67e8f9;
            display: inline-block;
        }
        .vscode-breadcrumb {
            background: #1e1e1e !important;
            border-left: 1px solid #333333;
            border-right: 1px solid #333333;
            border-bottom: 1px solid #2a2a2a;
            padding: 0.2rem 0.85rem;
            font-family: "JetBrains Mono", monospace;
            font-size: 0.72rem;
            color: #cbd5e1 !important;
        }

        /* VS Code Left Activity Bar */
        .vscode-activity-bar {
            background: #181818 !important;
            border: 1px solid #2b2b2b;
            border-right: none;
            height: 318px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: space-between;
            padding: 0.55rem 0;
            color: #9ca3af !important;
        }
        .vscode-act-group {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 14px;
        }
        .vscode-act-active {
            color: #ffffff !important;
            border-left: 2px solid #ffffff;
            padding-left: 6px;
            margin-left: -8px;
        }

        /* Seamless Dark Blending for streamlit-ace iframe inside VS Code Window */
        iframe[title*="streamlit_ace"] {
            background-color: #1e1e1e !important;
            border: 1px solid #2b2b2b !important;
            border-left: none !important;
            border-radius: 0 !important;
            display: block !important;
        }

        /* VS Code Bottom Terminal Header & Status Bar */
        .vscode-terminal-tabs {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #181818 !important;
            border: 1px solid #2b2b2b;
            border-bottom: none;
            padding: 0.26rem 0.8rem;
            font-size: 0.71rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            color: #cbd5e1 !important;
            margin-top: 0.35rem;
        }
        .vscode-terminal-tabs span {
            color: #cbd5e1 !important;
        }
        .vscode-term-tab-active {
            color: #ffffff !important;
            border-bottom: 1.5px solid #3794ff;
            padding-bottom: 2px;
        }
        .vscode-terminal-prompt {
            font-family: "JetBrains Mono", "Fira Code", Consolas, monospace;
            font-size: 0.79rem;
            background: #181818 !important;
            border: 1px solid #334155 !important;
            border-radius: 6px;
            padding: 0.5rem 0.7rem;
            color: #f1f5f9 !important;
            margin-bottom: 0.45rem;
        }
        .vscode-terminal-prompt b {
            color: #ffffff !important;
        }
        .vscode-terminal-prompt code {
            background: #1e293b !important;
            color: #7dd3fc !important;
            border: 1px solid #334155 !important;
            padding: 0.08rem 0.3rem !important;
            border-radius: 4px !important;
        }
        .vscode-terminal-prompt span.ps-prefix {
            color: #67e8f9 !important;
            font-weight: 600;
        }
        .vscode-statusbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            background: #007acc !important;
            color: #ffffff !important;
            padding: 0.22rem 0.75rem;
            border-radius: 0 0 10px 10px;
            font-family: "JetBrains Mono", "Inter", sans-serif;
            font-size: 0.72rem;
            font-weight: 600;
            margin-top: 0.25rem;
        }
        .vscode-statusbar span {
            color: #ffffff !important;
        }

        /* Subtle Non-Interactive Desktop Dock Strip Underneath VS Code Window */
        .desktop-dock-strip {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #0f172a !important;
            border: 1px solid #334155 !important;
            border-radius: 10px;
            padding: 0.26rem 0.85rem;
            margin-top: 0.32rem;
            font-size: 0.72rem;
            color: #cbd5e1 !important;
            user-select: none;
        }
        .desktop-dock-strip div,
        .desktop-dock-strip span {
            color: #cbd5e1 !important;
        }
        .dock-icons {
            display: inline-flex;
            align-items: center;
            gap: 10px;
        }
        .dock-pill-vs {
            background: #1e293b !important;
            border: 1px solid #38bdf8 !important;
            color: #7dd3fc !important;
            padding: 0.05rem 0.4rem;
            border-radius: 5px;
            font-family: "JetBrains Mono", monospace;
            font-weight: 700;
            font-size: 0.68rem;
        }

        /* Amber & Emerald Console Callout Banners (Light Surface -> Dark Text) */
        .amber-callout {
            background: #fffbeb !important;
            border: 1px solid #f59e0b !important;
            border-left: 5px solid #d97706 !important;
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            color: #78350f !important;
            font-size: 0.85rem;
            line-height: 1.45;
            margin-bottom: 0.55rem;
        }
        .amber-callout b,
        .amber-callout span {
            color: #78350f !important;
        }
        .ok-callout {
            background: #ecfdf5 !important;
            border: 1px solid #10b981 !important;
            border-left: 5px solid #059669 !important;
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            color: #065f46 !important;
            font-size: 0.85rem;
            font-weight: 700;
            margin-bottom: 0.55rem;
        }
        .ok-callout b,
        .ok-callout span {
            color: #065f46 !important;
        }

        /* Dedicated Standing Orange Cat AI Agent Panel (Light Peach Surface -> Dark Text) */
        .cat-card {
            background: linear-gradient(165deg, #fff7ed 0%, #ffffff 100%) !important;
            border: 1px solid #fdba74 !important;
            border-radius: 16px;
            padding: 0.9rem;
            text-align: center;
            margin-bottom: 0.65rem;
            box-shadow: 0 6px 18px rgba(234, 88, 12, 0.14);
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }
        .cat-card div {
            color: #0f172a !important;
        }
        .cat-card:hover {
            transform: translateY(-2px);
            border-color: #ea580c !important;
        }
        .cat-photo-frame {
            display: inline-block;
            padding: 6px;
            border-radius: 16px;
            background: #ffffff;
            border: 1.5px solid #fdba74;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.1);
            animation: catGentleFloat 2.8s ease-in-out infinite alternate;
            margin-bottom: 0.4rem;
        }
        @keyframes catGentleFloat {
            0% { transform: translateY(0px) scale(1); }
            100% { transform: translateY(-4px) scale(1.02); }
        }
        .cat-photo {
            width: 96px;
            height: auto;
            display: block;
            border-radius: 12px;
        }
        .cat-fallback {
            width: 88px;
            height: 88px;
            border-radius: 14px;
            background: #ea580c !important;
            color: #ffffff !important;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2rem;
            font-weight: 800;
        }
        .cat-status-pill {
            display: inline-block;
            padding: 0.16rem 0.62rem;
            border-radius: 999px;
            background: #ffedd5 !important;
            border: 1px solid #fb923c !important;
            color: #9a3412 !important;
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        /* Redesigned Spacious Instructor Simulated Stage Distribution Pills (No Overlap) */
        .stage-dist-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 6px;
            margin: 0.5rem 0 0.85rem 0;
        }
        .stage-dist-pill {
            border-radius: 10px;
            padding: 0.45rem 0.35rem;
            text-align: center;
            border: 1px solid rgba(255, 255, 255, 0.25);
        }
        .stage-dist-name {
            font-size: 0.71rem;
            font-weight: 700;
            color: #f8fafc !important;
            line-height: 1.2;
        }
        .stage-dist-val {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.96rem;
            font-weight: 800;
            color: #ffffff !important;
            margin-top: 2px;
        }

        /* Clean Local Self-Check Rubric Grid */
        .rubric-item-card {
            background: #0d1320 !important;
            border: 1px solid #2b384f !important;
            border-radius: 12px;
            padding: 0.72rem 0.85rem;
            margin-bottom: 0.5rem;
        }
        .rubric-item-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            margin-bottom: 0.25rem;
        }
        .rubric-item-title {
            font-size: 0.88rem;
            font-weight: 800;
            color: #93c5fd !important;
        }
        .rubric-item-badge {
            font-family: "JetBrains Mono", monospace;
            font-size: 0.68rem;
            font-weight: 700;
            padding: 0.12rem 0.5rem;
            border-radius: 999px;
            background: #1e293b;
            border: 1px solid #475569;
            color: #e2e8f0 !important;
        }
        .rubric-item-desc {
            font-size: 0.84rem;
            color: #cbd5e1 !important;
            line-height: 1.48;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# TOP HEADER & ULTRA-CLEAR 15-SECOND ENTRY OVERVIEW
# =========================================================
def render_top_header() -> None:
    st.markdown(
        f"""
        <div class='ethics-top-bar'>
            <span>🛡️ {ETHICS_BANNER_TEXT}</span>
            <span class='ethics-pill'>RSLEIHE 2026–27 · Prototype Roadmap (20 Tasks / 50 Prompts)</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class='header-strip'>
            <div>
                <h1 class='lab-main-title'>Logic <span class='lab-title-gradient'>Bridge Lab</span></h1>
                <p class='lab-sub-caption'>{PROJECT_TITLE}</p>
            </div>
            <div>
                <span class='proto-badge'>Prototype Output · RAM-Only Sandbox</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_overview_landing() -> None:
    """15-second crystal-clear onboarding hero + oversized vivid transition CTA."""
    st.markdown(
        """
        <div class='b44-fast-hero'>
            <div class='b44-eyebrow'>WHAT YOU DO HERE · NO LOGIN · RAM-ONLY</div>
            <div class='b44-hero-headline'>Turn math rules into working Python—one guided task at a time.</div>
            <p class='b44-hero-one-liner'>
                Pick <b>1 Bridge Task</b> (~25–30 min): write a short solo plan first (15-min SRL rule),
                test real Python in a VS Code sandbox, and verify every AI clue before trusting it.
            </p>
            <div class='b44-quick-pills'>
                <span class='b44-qpill'>1 · Plan solo first</span>
                <span class='b44-qpill'>2 · Code &amp; run tests in RAM</span>
                <span class='b44-qpill'>3 · Audit AI hints (no full copy-paste)</span>
                <span class='b44-qpill'>5 Prototype Tasks available</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Oversized, Vivid Primary Transition CTA + Secondary Jump Button
    st.markdown("<div class='hero-cta-zone'>", unsafe_allow_html=True)
    cta1, cta2 = st.columns([1.45, 1.0], gap="medium")
    with cta1:
        if st.button("🚀 Start Bridge Session (Task 1) →", type="primary", use_container_width=True):
            st.session_state.show_overview = False
            st.session_state.stage = "Think"
            st.rerun()
    with cta2:
        st.markdown(
            """
            <a href='#problem-in-plain-words' class='hero-secondary-link'>
               See a worked example first ↓
            </a>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)

    # Section 1: HOW A SESSION RUNS (3 simple moves)
    h_left, h_right = st.columns([1.55, 1.15], gap="large")
    with h_left:
        st.markdown(
            """
            <div class='b44-eyebrow'>HOW A SESSION RUNS</div>
            <div class='b44-section-title'>One bridge task, ~25–30 minutes, three moves.</div>
            """,
            unsafe_allow_html=True,
        )
    with h_right:
        st.markdown(
            """
            <p class='b44-section-sub' style='padding-top:0.45rem;'>
                Start with <b>Task 1</b> now. Five Prototype tasks are unlocked across multiple sessions
                (part of a 20-task / 50-prompt Prototype roadmap, not all validated yet).
            </p>
            """,
            unsafe_allow_html=True,
        )

    m1, m2, m3 = st.columns(3, gap="medium")
    with m1:
        st.markdown(
            """
            <div class='b44-move-card'>
                <div class='b44-move-top'>
                    <div class='b44-move-icon'>01</div>
                    <div class='b44-move-step'>5 MIN · UNDERSTAND</div>
                </div>
                <div class='b44-move-heading'>Read the math rule</div>
                <div class='b44-move-body'>
                    See a plain-English goal, an everyday table, and edge cases before touching syntax.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            """
            <div class='b44-move-card'>
                <div class='b44-move-top'>
                    <div class='b44-move-icon'>02</div>
                    <div class='b44-move-step'>8 MIN (+15M SOLO RULE)</div>
                </div>
                <div class='b44-move-heading'>Plan before you type</div>
                <div class='b44-move-body'>
                    Write inputs, step updates, and stopping rules solo to unlock Socratic GenAI clues.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            """
            <div class='b44-move-card'>
                <div class='b44-move-top'>
                    <div class='b44-move-icon'>03</div>
                    <div class='b44-move-step'>12 MIN · CODE &amp; AUDIT</div>
                </div>
                <div class='b44-move-heading'>Run tests &amp; audit</div>
                <div class='b44-move-body'>
                    Write Python in the VS Code editor, run RAM tests, and check every line as Auditor.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Concept Chips Strip
    chips_html = "".join(f"<span class='b44-chip'>{html_lib.escape(c)}</span>" for c in CONCEPT_CHIPS)
    st.markdown(
        f"""
        <div class='b44-chip-strip'>
            <div class='b44-chip-header'>
                <span class='b44-eyebrow' style='margin:0;'>CONCEPTS PRACTICED ACROSS THE 5 PROTOTYPE TASKS</span>
                <span style='font-family:"JetBrains Mono",monospace; font-size:0.78rem; color:#94a3b8;'>Multi-Session Suite</span>
            </div>
            <div>{chips_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Section 2: THE PROBLEM, IN PLAIN WORDS (Two-Column Showcase)
    st.markdown("<div id='problem-in-plain-words'></div>", unsafe_allow_html=True)
    p_left, p_right = st.columns([1.05, 1.25], gap="large")

    with p_left:
        st.markdown(
            """
            <div class='b44-eyebrow'>EXAMPLE PROBLEM, IN PLAIN WORDS</div>
            <div class='b44-problem-quote'>“Find the biggest number that divides both.”</div>
            <p class='b44-section-sub'>
                In Bridge Task 3, you share <code>a</code> and <code>b</code> candies into equal gift bags:
                <code>share_candies(12, 8) = 4</code>. Write Python so it works for any pair—including <code>0</code>.
            </p>
            <div class='b44-stuck-box'>
                <div class='b44-eyebrow' style='margin-bottom:0.25rem;'>WHY STUDENTS GET STUCK (LOGIC-SYNTAX GAP)</div>
                <p style='margin:0; font-size:0.94rem; color:#e2e8f0; line-height:1.5;'>
                    Most students know GCD by hand, yet hit a <b>Production Halting Point</b> when translating
                    simultaneous updates <code>(a, b) = (b, a % b)</code> without overwriting <code>a</code> first.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with p_right:
        st.markdown(
            """
            <div class='b44-spec-panel'>
                <div class='b44-tri-grid'>
                    <div class='b44-tri-cell'>
                        <div class='b44-tri-label'>YOU ARE GIVEN</div>
                        <div class='b44-tri-val'>two whole numbers, <code>a</code> and <code>b</code></div>
                    </div>
                    <div class='b44-tri-cell'>
                        <div class='b44-tri-label'>YOU MUST RETURN</div>
                        <div class='b44-tri-val'>one integer: their largest common divisor</div>
                    </div>
                    <div class='b44-tri-cell'>
                        <div class='b44-tri-label'>YOU ARE CHECKED BY</div>
                        <div class='b44-tri-val'>4 RAM tests (2 examples + 2 boundary cases)</div>
                    </div>
                </div>
                <div class='b44-eyebrow' style='margin-bottom:0.4rem;'>WORKED EXAMPLES YOU CAN CHECK BY HAND</div>
                <div class='b44-ex-row'>
                    <span class='b44-ex-call'>share_candies(12, 8)</span>
                    <span class='b44-ex-res'>4 <span class='b44-ex-note'>· 4 divides both</span></span>
                </div>
                <div class='b44-ex-row'>
                    <span class='b44-ex-call'>share_candies(24, 18)</span>
                    <span class='b44-ex-res'>6 <span class='b44-ex-note'>· 12 does not divide 18</span></span>
                </div>
                <div class='b44-ex-row'>
                    <span class='b44-ex-call'>share_candies(7, 5)</span>
                    <span class='b44-ex-res'>1 <span class='b44-ex-note'>· coprime</span></span>
                </div>
                <div class='b44-ex-row'>
                    <span class='b44-ex-call'>share_candies(9, 0)</span>
                    <span class='b44-ex-res'>9 <span class='b44-ex-note'>· every non-zero number divides 0</span></span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.85rem;'></div>", unsafe_allow_html=True)

    # Collapsible Secondary Framework Bubble
    with st.expander("🧭 Trio Partnership, Three Editorial Gaps & Pilot Evaluation Framework (Team 2635)", expanded=False):
        g1, g2 = st.columns(2, gap="medium")
        with g1:
            st.markdown("**Trio Partnership Logic Bridge**")
            st.write(
                "Students act as Active Co-creators through structured study reflections, manual code refinement, "
                "and Third-Eye auditing of AI suggestions (Sweller, 2011). Teachers act as Learning Designers and "
                "Ethical Mentors who curate curriculum-compliant tasks and enforce academic integrity limits. GenAI "
                "tools—ChatGPT Logic Mode (5.4) for mathematical reasoning and Gemini Debug Mode (3.1 Pro) for "
                "technical tracing—operate strictly as Socratic scaffolds inside the Zone of Proximal Development."
            )
            st.markdown("**Three Gaps Addressed by the Trio Model**")
            st.write(
                "To close the **teaching–learning gap**, AI tools supply timely ZPD hints while teachers design "
                "structured scaffolds. To close the **pedagogical–technology gap**, students co-design logs and "
                "verify whether AI clues align with course pedagogy. To close the **learning–technology gap**, "
                "students practice Socratic prompting and boundary testing so AI supports rather than replaces thought."
            )
        with g2:
            st.markdown("**Pilot Timeline, Scope & Evaluation Integrity**")
            st.write(
                "Designed for introductory Python courses within the MIT / AI and Educational Technology context, "
                "Phase 1 (Mar–Aug 2026) focuses on task preparation and Phase 2 (Sep–Dec 2026) on classroom "
                "execution. The broader repository roadmap covers 20 bridge tasks and 50 prompt templates; "
                "5 Prototype tasks are active here, and any learning gain target is framed as an ambitious design "
                "goal to be validated with clear instruments rather than claimed as achieved empirical data."
            )
            st.write(
                "**Zero-Data Ethics & References:** Because no institutional ethics approval for data collection "
                "is in place, zero participant counts, field notes, surveys, or student artifacts are stored. "
                "References (APA 7): Sweller, J. (2011). *Cognitive load theory*. Psychology of Learning and "
                "Motivation, 55, 37–76; Vygotsky, L. S. (1978). *Mind in society*. Harvard University Press."
            )


# =========================================================
# TOP 5-STAGE WORKBENCH RAIL & KNOWLEDGE CARD DRAWER
# =========================================================
def render_top_stage_rail(task: Dict[str, Any]) -> None:
    st.markdown("<div class='stage-rail-wrap'>", unsafe_allow_html=True)
    c_ov, c_task, c_stages, c_mode, c_drawer = st.columns([0.68, 1.32, 3.12, 1.02, 0.96], gap="small")

    with c_ov:
        st.markdown("<div class='rail-helper-label'>Guide</div>", unsafe_allow_html=True)
        if st.button("⌂ Home", key="back_to_overview_btn", use_container_width=True):
            st.session_state.show_overview = True
            st.rerun()

    with c_task:
        st.markdown("<div class='rail-helper-label'>Choose 1 task (25–30 min)</div>", unsafe_allow_html=True)
        task_ids = [t["id"] for t in PROTOTYPE_TASKS]
        chosen_id = st.selectbox(
            "Prototype Task Suite (5 tasks · multi-session)",
            options=task_ids,
            index=task_ids.index(st.session_state.selected_task_id),
            format_func=lambda tid: (
                f"{'✓ ' if tid in st.session_state.completed_tasks else ''}"
                f"{get_task_by_id(tid)['short_title']} [Prototype]"
            ),
            label_visibility="collapsed",
        )
        if chosen_id != st.session_state.selected_task_id:
            st.session_state.selected_task_id = chosen_id
            st.rerun()

    with c_stages:
        st.markdown("<div class='rail-helper-label'>Think–Pair–GenAI–Audit–Reflect Workflow</div>", unsafe_allow_html=True)
        scols = st.columns([0.92, 0.84, 1.48, 0.88, 0.98], gap="small")
        for idx, stg in enumerate(WORKFLOW_STAGES):
            with scols[idx]:
                is_active = st.session_state.stage == stg
                if st.button(
                    stg,
                    key=f"stage_btn_{stg}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                ):
                    st.session_state.stage = stg
                    st.rerun()

    with c_mode:
        st.markdown("<div class='rail-helper-label'>Mode & RAM</div>", unsafe_allow_html=True)
        m1, m2 = st.columns([1.32, 0.88], gap="small")
        with m1:
            mode_val = st.radio(
                "View",
                options=["Student", "Instructor"],
                index=0 if st.session_state.view_mode == "Student" else 1,
                horizontal=True,
                label_visibility="collapsed",
            )
            if mode_val != st.session_state.view_mode:
                st.session_state.view_mode = mode_val
                st.rerun()
        with m2:
            if st.button("Reset", help="Clear all RAM session state", use_container_width=True):
                reset_ram_session()
                st.rerun()

    with c_drawer:
        st.markdown("<div class='rail-helper-label'>Bridge Cards</div>", unsafe_allow_html=True)
        with st.popover("📚 Knowledge Cards", use_container_width=True):
            st.markdown("#### Math-to-Python Bridge Cards")
            st.caption("Click Insert minimal example to append a snippet into your editor without resetting your work.")
            for idx, card in enumerate(KNOWLEDGE_CARDS):
                st.markdown(f"**{card['title']}**")
                kc1, kc2 = st.columns(2, gap="small")
                with kc1:
                    st.caption("Math Notation")
                    st.latex(card["latex"])
                with kc2:
                    st.caption("Python Equivalent")
                    st.code(card["python"], language="python")
                st.button(
                    "Insert minimal example",
                    key=f"insert_kc_{task['id']}_{idx}",
                    on_click=append_snippet_to_editor,
                    args=(task["id"], card["snippet"]),
                    use_container_width=True,
                )
                st.markdown("---")

    st.markdown("</div>", unsafe_allow_html=True)


# =========================================================
# LEFT SCAFFOLD PANE: STUDENT 5-STAGE MORPHING VIEW
# =========================================================
def render_student_think_stage(task: Dict[str, Any]) -> None:
    st.markdown(f"#### {task['title']}")
    st.markdown(
        f"<span class='proto-badge'>{task['status']} · {task['pedagogy']} · ~25–30 min single session</span>",
        unsafe_allow_html=True,
    )
    st.write(f"**Your Goal:** {task['goal']}")

    st.markdown("**Concrete Everyday Example**")
    st.table(task["example_table"])

    st.markdown(
        f"""
        <div class='rule-callout-navy'>
            <p style='margin:0 0 0.4rem 0;'><b>Plain-English Step Rule:</b> <code>{html_lib.escape(task['simple_rule'])}</code></p>
            <p style='margin:0;'><b>Watch out for:</b> {html_lib.escape(task['watch_out'])}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Formal Mathematical Specification (Optional)", expanded=False):
        st.latex(task["formal_latex"])
        st.caption("Four Task Stages: Mathematical Logic → Algorithmic Decomposition → Python Implementation → GenAI Reflection.")

    with st.expander("📜 SRL Contract (15-Min Solo Rule) & Trio Partnership", expanded=False):
        st.write(
            "**SRL Contract:** Complete 15 minutes of independent solo Think reasoning before requesting GenAI "
            "assistance (within your ~25–30 min single-task session). Submitting unmarked AI-generated code incurs a "
            "**20% penalty**."
        )
        st.write(
            "**Trio Partnership Logic Bridge:** Students act as Active Co-creators (study logs, manual code "
            "improvement, auditing AI output), Teachers act as Learning Designers & Ethical Mentors, and GenAI "
            "Tools act as Socratic Cognitive Scaffolds within the Zone of Proximal Development (ZPD)."
        )
        if st.button("Start / Check 15-Min Solo Think Timer (RAM)", use_container_width=True):
            if st.session_state.think_timer_start is None:
                st.session_state.think_timer_start = time.time()
            st.rerun()
        if st.session_state.think_timer_start is not None:
            elapsed = int(time.time() - st.session_state.think_timer_start)
            rem = max(0, 15 * 60 - elapsed)
            mins, secs = divmod(rem, 60)
            st.caption(f"Solo Think timer active in RAM: **{mins:02d}:{secs:02d}** remaining.")

    st.markdown("**Structured Solo Plan (Unlocks GenAI Support)**")
    st.session_state.think_inputs[task["id"]] = st.text_input(
        "1. Inputs (names & types):",
        value=st.session_state.think_inputs[task["id"]],
        placeholder="e.g., start (int), step (int), weeks (int >= 0)",
        key=f"ti_{task['id']}",
    )
    st.session_state.think_step[task["id"]] = st.text_input(
        "2. State update per step:",
        value=st.session_state.think_step[task["id"]],
        placeholder="e.g., Add start + w * step to total on each step w",
        key=f"ts_{task['id']}",
    )
    st.session_state.think_stop[task["id"]] = st.text_input(
        "3. Stopping condition:",
        value=st.session_state.think_stop[task["id"]],
        placeholder="e.g., Stop after weeks iterations and return total",
        key=f"tp_{task['id']}",
    )

    st.session_state.srl_contract_ack = st.checkbox(
        "SRL Contract: I reasoned solo first (15-min solo rule) and will audit every AI clue before trusting it.",
        value=st.session_state.srl_contract_ack,
    )

    if st.button("Submit Initial Plan & Unlock GenAI Support →", type="primary", use_container_width=True):
        has_plan = any(
            [
                st.session_state.think_inputs[task["id"]].strip(),
                st.session_state.think_step[task["id"]].strip(),
                st.session_state.think_stop[task["id"]].strip(),
            ]
        )
        if not has_plan:
            st.warning("Enter at least one structured line (Inputs, State update, or Stopping condition) first.")
        else:
            st.session_state.think_submitted[task["id"]] = True
            st.session_state.stage = "Pair"
            st.rerun()


def render_student_pair_stage(task: Dict[str, Any]) -> None:
    st.markdown("#### Pair Comparison · Think–Pair–GenAI")
    if st.session_state.sim_lock_pair:
        st.warning("Instructor Demo Toggle: Pair stage is currently locked for whole-class discussion.")
        return

    my_in = html_lib.escape(st.session_state.think_inputs[task["id"]].strip() or "(Not entered yet — fill in Think stage)")
    my_step = html_lib.escape(st.session_state.think_step[task["id"]].strip() or "(Not entered yet)")
    my_stop = html_lib.escape(st.session_state.think_stop[task["id"]].strip() or "(Not entered yet)")

    st.markdown(
        f"""
        <div class='scaffold-card'>
            <div style='font-size:0.76rem; font-weight:800; color:#1d4ed8 !important; text-transform:uppercase;'>
                Your Plan (Volatile RAM Only)
            </div>
            <p style='margin:0.35rem 0 0.2rem 0; font-size:0.9rem;'><b>Inputs:</b> {my_in}</p>
            <p style='margin:0.2rem 0; font-size:0.9rem;'><b>State update per step:</b> {my_step}</p>
            <p style='margin:0.2rem 0 0 0; font-size:0.9rem;'><b>Stopping condition:</b> {my_stop}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    peer = task["simulated_peer"]
    tags_html = "".join(f"<span class='mismatch-tag'>{html_lib.escape(t)}</span>" for t in peer["tags"])
    st.markdown(
        f"""
        <div class='scaffold-card'>
            <div style='font-size:0.74rem; font-weight:800; color:#92400e !important; text-transform:uppercase;'>
                Sample Peer Plan (Simulated Scaffold — not collected peer data)
            </div>
            <p style='margin:0.35rem 0 0.2rem 0; font-size:0.9rem;'><b>Inputs:</b> {html_lib.escape(peer['inputs'])}</p>
            <p style='margin:0.2rem 0; font-size:0.9rem;'><b>State update per step:</b> {html_lib.escape(peer['state_update'])}</p>
            <p style='margin:0.2rem 0 0.35rem 0; font-size:0.9rem;'><b>Stopping condition:</b> {html_lib.escape(peer['stopping_condition'])}</p>
            <div>{tags_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption("Zero-Data Compliance: The peer card above is a static simulated scaffold, never real student records.")
    if st.button("Proceed to GenAI Support →", type="primary", use_container_width=True):
        st.session_state.stage = "GenAI Support"
        st.rerun()


def render_student_genai_stage(task: Dict[str, Any]) -> None:
    st.markdown("#### GenAI Support · Socratic Cognitive Scaffold")

    if st.session_state.sim_lock_genai:
        st.warning("Instructor Demo Toggle: GenAI Support is currently locked for whole-class sync.")
        return

    if not st.session_state.think_submitted.get(task["id"], False):
        st.warning(
            "GenAI Support is locked under the SRL Contract until you submit your initial structured plan "
            "in the Think stage."
        )
        if st.button("← Go to Think Stage to Submit Plan", type="primary", use_container_width=True):
            st.session_state.stage = "Think"
            st.rerun()
        return

    # Preserved Standing Orange Cat AI Agent Dedicated Card
    cat_uri = _load_asset_image_base64("assets/cat_stand.jpg")
    if cat_uri:
        cat_img = f"<img src='{cat_uri}' alt='Standing Orange Cat AI Agent' class='cat-photo' />"
    else:
        cat_img = "<div class='cat-fallback'>🐱</div>"

    is_open = st.session_state.cat_agent_open
    if not is_open:
        st.markdown(
            f"""
            <div class='cat-card'>
                <div class='cat-photo-frame'>{cat_img}</div><br>
                <span class='cat-status-pill'>AI Agent · Standing By</span>
                <div style='font-size:0.95rem; font-weight:800; color:#0f172a !important; margin-top:0.25rem;'>
                    Orange Cat Socratic Tutor (ZPD Scaffold)
                </div>
                <div style='font-size:0.82rem; color:#334155 !important; margin-top:0.2rem;'>
                    ChatGPT Logic Mode (5.4) &amp; Gemini Debug Mode (3.1 Pro) · Session-only RAM.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🐱 Open Cat Agent", type="primary", use_container_width=True):
            st.session_state.cat_agent_open = True
            st.rerun()

        with st.expander("🌉 How Trio Roles Bridge the Three Gaps", expanded=False):
            st.write(
                "**Teaching–Learning Gap:** GenAI tools deliver immediate ZPD hints while teachers design structured "
                "scaffolds. **Pedagogical–Technology Gap:** Students co-design learning logs and audit whether AI "
                "suggestions match course goals. **Learning–Technology Gap:** Students verify edge cases manually so "
                "AI acts as a cognitive scaffold rather than a replacement for human thought."
            )
        return

    # Expanded Orange Cat Agent -> Base44 "AI studio" UI
    responses = st.session_state.cat_responses.get(task["id"], [])
    msg_count = len(responses)

    st.markdown(
        f"""
        <div class='ai-studio-header'>
            <div class='ai-studio-title-wrap'>
                <div class='ai-studio-sparkle'>✦</div>
                <div>
                    <div class='ai-studio-title'>AI studio</div>
                    <div class='ai-studio-sub'>BRIDGE {html_lib.escape(task['short_title'].upper())}</div>
                </div>
            </div>
            <span class='socratic-guard-pill'>◎ socratic guard on</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tc1, tc2, tc3, tc4 = st.columns([1.25, 1.45, 0.45, 0.45], gap="small")
    with tc1:
        if st.button("+ new session", key=f"studio_new_{task['id']}", use_container_width=True):
            st.session_state.cat_responses[task["id"]] = []
            st.session_state.cat_show_scope[task["id"]] = False
            st.session_state.cat_copied_notice[task["id"]] = False
            st.rerun()
    with tc2:
        st.markdown(
            f"<div class='session-counter-pill' style='text-align:center; padding:0.55rem 0.4rem;'>New session · {msg_count} msg</div>",
            unsafe_allow_html=True,
        )
    with tc3:
        if st.button("🗑", key=f"studio_clear_{task['id']}", help="Clear session messages in RAM", use_container_width=True):
            st.session_state.cat_responses[task["id"]] = []
            st.rerun()
    with tc4:
        if st.button("✕", key=f"studio_close_{task['id']}", help="Collapse to standing Orange Cat", use_container_width=True):
            st.session_state.cat_agent_open = False
            st.rerun()

    mode_options = [
        "ChatGPT Logic Mode (5.4)",
        "Gemini Debug Mode (3.1 Pro)",
        "Auditor Third-Eye Mode",
    ]
    curr_mode = st.session_state.agent_mode if st.session_state.agent_mode in mode_options else mode_options[0]
    selected_mode = st.selectbox(
        "Cognitive Scaffold Mode",
        options=mode_options,
        index=mode_options.index(curr_mode),
        key=f"cat_mode_{task['id']}",
        label_visibility="collapsed",
    )
    if selected_mode != st.session_state.agent_mode:
        st.session_state.agent_mode = selected_mode
        st.rerun()

    if msg_count == 0 and not st.session_state.cat_is_thinking.get(task["id"], False):
        st.markdown(
            """
            <div class='ai-studio-welcome'>
                Ask about mathematics or programming. The tutor sees your current mission,
                your Think and Pair notes, and your live editor code — and it will guide rather
                than hand over the answer.
            </div>
            """,
            unsafe_allow_html=True,
        )
        suggestions = [
            "Diagnose the logic in my current editor code",
            "Give me a Socratic hint for this task without full code",
            "Explain boundary/edge cases in my current code",
        ]
        for idx, sug in enumerate(suggestions):
            if st.button(sug, key=f"studio_sug_{task['id']}_{idx}", use_container_width=True):
                submit_studio_prompt(task, sug)
                st.rerun()

    if st.session_state.cat_is_thinking.get(task["id"], False):
        pending_q = st.session_state.cat_pending_prompt.get(task["id"], "")
        st.markdown(
            f"<div class='ai-user-bubble'>{html_lib.escape(pending_q)}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class='ai-studio-thinking'>
                <div class='ai-studio-spinner'></div>
                <span>Reading your code and reasoning through a hint...</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        time.sleep(0.55)
        live_code = st.session_state.code_buffers.get(task["id"], task["starter_code"])
        reply_obj = build_socratic_studio_reply(
            pending_q,
            task,
            live_code,
            st.session_state.agent_mode,
            st.session_state.active_role,
        )
        st.session_state.cat_responses[task["id"]].append(
            {
                "prompt": pending_q,
                "mode": st.session_state.agent_mode,
                "html": reply_obj["html"],
                "scope": reply_obj["scope"],
                "plain": reply_obj["plain"],
            }
        )
        st.session_state.cat_is_thinking[task["id"]] = False
        st.session_state.cat_pending_prompt[task["id"]] = ""
        st.rerun()

    if responses:
        latest = responses[-1]
        st.markdown(
            f"<div class='ai-user-bubble'>{html_lib.escape(latest['prompt'])}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class='ai-tutor-card'>
                <div class='ai-tutor-card-head'>
                    <span class='ai-tutor-label'>LOGIC BRIDGE TUTOR</span>
                    <span class='ai-tutor-guard-tag'>socratic guard · on</span>
                </div>
                <div class='ai-tutor-body'>{latest['html']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        fa1, fa2, fa3 = st.columns([1.35, 0.75, 1.2], gap="small")
        with fa1:
            if st.button("≡ how this reply was scoped", key=f"scope_btn_{task['id']}", use_container_width=True):
                st.session_state.cat_show_scope[task["id"]] = not st.session_state.cat_show_scope.get(task["id"], False)
                st.rerun()
        with fa2:
            if st.button("⧉ copy", key=f"copy_btn_{task['id']}", use_container_width=True):
                st.session_state.cat_copied_notice[task["id"]] = True
                st.rerun()
        with fa3:
            if st.button("◫ Log to Audit stage", key=f"log_btn_{task['id']}", use_container_width=True):
                st.session_state.stage = "Audit"
                st.rerun()

        if st.session_state.cat_show_scope.get(task["id"], False):
            st.caption(latest["scope"])
        if st.session_state.cat_copied_notice.get(task["id"], False):
            st.code(latest["plain"], language="text")

    with st.form(key=f"studio_chat_form_{task['id']}", clear_on_submit=True):
        q_col, s_col = st.columns([4.2, 0.9], gap="small")
        with q_col:
            user_question = st.text_input(
                "Ask AI studio",
                placeholder="Ask a math or programming question...",
                label_visibility="collapsed",
            )
        with s_col:
            sent = st.form_submit_button("➤", type="primary", use_container_width=True)
        if sent and user_question.strip():
            submit_studio_prompt(task, user_question)
            st.rerun()

    st.markdown(
        """
        <div class='ai-studio-input-hint'>
            <span>Enter sends · Shift + Enter for a new line</span>
            <span>Session-only RAM · Never saved or transmitted.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_student_audit_stage(task: Dict[str, Any]) -> None:
    st.markdown("#### Audit · Third-Eye Verification")
    st.markdown(
        """
        <div class='scaffold-card-amber'>
            <div style='font-size:0.76rem; font-weight:800; color:#92400e !important; text-transform:uppercase;'>
                Auditor / Third-Eye Reminder
            </div>
            <p style='margin:0.25rem 0 0 0; font-size:0.88rem; color:#78350f !important;'>
                As an Active Co-creator, audit every line before trusting it. Unmarked AI-generated code carries
                a 20% penalty under the SRL Contract.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    checks = st.session_state.audit_checks
    checks["zero_index"] = st.checkbox("Zero-based indexing checked", value=checks["zero_index"])
    checks["loop_boundary"] = st.checkbox("Loop boundary tested", value=checks["loop_boundary"])
    checks["no_unverified_ai"] = st.checkbox("No unverified AI lines kept", value=checks["no_unverified_ai"])

    code_lines = st.session_state.code_buffers.get(task["id"], task["starter_code"]).splitlines()
    max_line = max(1, len(code_lines))
    st.session_state.audit_verified_line = st.number_input(
        "Tag an edited or verified line number from the right-hand editor:",
        min_value=1,
        max_value=max_line,
        value=min(st.session_state.audit_verified_line, max_line),
        step=1,
    )
    tagged_preview = code_lines[st.session_state.audit_verified_line - 1].strip() or "(blank line)"
    st.code(f"Line {st.session_state.audit_verified_line}: {tagged_preview}", language="python")

    all_checked = all(checks.values()) and st.session_state.audit_verified_line >= 1
    if st.button("Confirm Audit & Advance to Reflect →", type="primary", use_container_width=True):
        if not all_checked:
            st.warning("Please check all 3 audit boxes and tag at least one verified line number before advancing.")
        else:
            st.session_state.stage = "Reflect"
            st.rerun()


def render_student_reflect_stage(task: Dict[str, Any]) -> None:
    st.markdown("#### Reflect · GenAI Reflection & Prototype vs. Validated Status")

    my_step = html_lib.escape(st.session_state.think_step.get(task["id"], "").strip() or "(No Think note recorded yet)")
    current_code = st.session_state.code_buffers.get(task["id"], task["starter_code"])
    passed_flag = task["id"] in st.session_state.completed_tasks

    st.markdown(
        f"""
        <div class='scaffold-card'>
            <div style='font-size:0.75rem; font-weight:800; color:#1d4ed8 !important; text-transform:uppercase;'>
                Your Initial Think Note
            </div>
            <p style='margin:0.25rem 0 0 0; font-size:0.9rem; color:#0f172a !important;'>{my_step}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    status_label = "Prototype Output Verified in RAM" if passed_flag else "Prototype Output (In Progress)"
    st.caption(f"Current Code Structure ({status_label}):")
    st.code(current_code, language="python")

    st.session_state.reflect_habit[task["id"]] = st.text_area(
        "Which math habit behaved differently in Python code? (RAM-only, never saved)",
        value=st.session_state.reflect_habit[task["id"]],
        height=76,
        placeholder="e.g., In math sequences Week 1 starts at index 1, whereas Python range() starts at 0.",
        key=f"ref_area_{task['id']}",
    )
    st.caption("Zero-Data Note: Reflections live strictly in volatile st.session_state and are never stored or transmitted.")

    with st.expander("📊 Local Self-Check Rubric (RAM-Only Formative Constructs)", expanded=False):
        st.caption(
            "Constructs aligned with the Cyclic Refinement Framework (AIERS/AIMS serve as conceptual lenses only; "
            "nothing is recorded or transmitted)."
        )
        for item in LOCAL_SELF_CHECK_RUBRIC:
            st.markdown(
                f"""
                <div class='rubric-item-card'>
                    <div class='rubric-item-head'>
                        <span class='rubric-item-title'>{html_lib.escape(item['construct'])}</span>
                        <span class='rubric-item-badge'>{html_lib.escape(item['status'])}</span>
                    </div>
                    <div class='rubric-item-desc'>{html_lib.escape(item['focus'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with st.expander("📋 Project Governance, Three Gaps & Sustainability (Team 2635)", expanded=False):
        st.write(
            "**Prototype vs. Validated Scope:** The broader toolkit roadmap spans 20 GenAI-powered bridge tasks "
            "and 50 prompt templates (Prototype repository scope, not all validated yet). Five Prototype tasks are "
            "available across multiple ~25–30 minute sessions, and Prototype Outputs in this RAM sandbox are "
            "explicitly distinguished from Validated Outputs verified against curriculum rubrics."
        )
        st.write(
            "**Cyclic Refinement Evaluation & Pilot Context:** Designed for introductory Python courses in the MIT / "
            "AI and Educational Technology context (Phase 1 Mar–Aug 2026 preparation; Phase 2 Sep–Dec 2026 execution; "
            "zero participant counts fabricated). Any improvement target is framed as an ambitious design goal to be "
            "validated with clear rubrics rather than claimed as achieved empirical data."
        )
        st.write(
            "**Three Gaps & Structural Sustainability:** The Trio Model bridges the **teaching–learning gap** "
            "(AI ZPD hints + teacher-designed scaffolds), the **pedagogical–technology gap** (students co-designing "
            "study logs and auditing AI clues), and the **learning–technology gap** (students testing boundary edge "
            "cases rather than copying code). Departmental teaching teams maintain Trio materials, lightweight "
            "institutional API quotas support sustainable usage, and workshops share reusable templates across STEM."
        )
        st.caption(
            "References (APA 7): Sweller, J. (2011). Cognitive load theory. Psychology of Learning and Motivation, 55, "
            "37–76. · Vygotsky, L. S. (1978). Mind in society. Harvard University Press."
        )


# =========================================================
# INSTRUCTOR VIEW: SIMULATED CLASSROOM DEMO (ZERO LIVE DATA)
# =========================================================
@st.dialog("Project to Screen · Simulated Bottleneck Comparison")
def show_projected_bottleneck_dialog(bn: Dict[str, Any]) -> None:
    st.caption("Simulated Classroom Demo · No Live Student Data Collected")
    st.markdown(f"### {bn['title']}")
    st.write(bn["summary"])

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown("**Mathematical Rule**")
        st.markdown("<div class='dialog-math-box'>", unsafe_allow_html=True)
        st.latex(bn["math_rule"])
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown("**Buggy Python Pattern**")
        st.code(bn["buggy_code"], language="python")

    st.markdown(
        f"""
        <div class='dialog-prompt-box'>
            <b>Class Discussion Prompt:</b> {html_lib.escape(bn['discussion_prompt'])}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_instructor_left_pane() -> None:
    st.markdown("#### Simulated Classroom Demo · No Live Student Data Collected")
    st.caption(
        "Illustrative whole-class orchestration view using static simulated counts in RAM. "
        "Zero student IDs, telemetry, or live records exist."
    )

    st.markdown("**Simulated Stage Distribution (Static Demo Counts)**")
    st.markdown(
        """
        <div class='stage-dist-grid'>
            <div class='stage-dist-pill' style='background:#1e3a8a;'>
                <div class='stage-dist-name'>Think</div>
                <div class='stage-dist-val'>9</div>
            </div>
            <div class='stage-dist-pill' style='background:#1d4ed8;'>
                <div class='stage-dist-name'>Pair</div>
                <div class='stage-dist-val'>10</div>
            </div>
            <div class='stage-dist-pill' style='background:#2563eb;'>
                <div class='stage-dist-name'>GenAI</div>
                <div class='stage-dist-val'>11</div>
            </div>
            <div class='stage-dist-pill' style='background:#0369a1;'>
                <div class='stage-dist-name'>Audit</div>
                <div class='stage-dist-val'>7</div>
            </div>
            <div class='stage-dist-pill' style='background:#0f766e;'>
                <div class='stage-dist-name'>Reflect</div>
                <div class='stage-dist-val'>5</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("**Whole-Class Pacing Controls (RAM-Only Session Toggles)**")
    t1, t2 = st.columns(2, gap="small")
    with t1:
        st.session_state.sim_lock_pair = st.toggle(
            "Lock Pair Stage",
            value=st.session_state.sim_lock_pair,
            help="Demonstrates instructor pacing control in st.session_state only.",
        )
    with t2:
        st.session_state.sim_lock_genai = st.toggle(
            "Lock GenAI Support",
            value=st.session_state.sim_lock_genai,
            help="Demonstrates holding GenAI Support until the 15-minute solo Think phase finishes.",
        )

    st.markdown("**Simulated Common Bottlenecks (Anonymized Demo Cards)**")
    for bn in SIMULATED_BOTTLENECKS:
        st.markdown(
            f"""
            <div class='scaffold-card'>
                <div style='font-size:0.72rem; font-weight:800; color:#92400e !important; text-transform:uppercase;'>
                    {html_lib.escape(bn['badge'])}
                </div>
                <div style='font-size:0.95rem; font-weight:700; color:#0f172a !important; margin:0.2rem 0;'>
                    {html_lib.escape(bn['title'])}
                </div>
                <div style='font-size:0.86rem; color:#1e293b !important;'>{html_lib.escape(bn['summary'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Project to screen", key=f"proj_{bn['id']}", type="primary", use_container_width=True):
            show_projected_bottleneck_dialog(bn)

    with st.expander("📊 Local Self-Check Rubric & Structural Sustainability", expanded=False):
        for item in LOCAL_SELF_CHECK_RUBRIC:
            st.markdown(
                f"""
                <div class='rubric-item-card'>
                    <div class='rubric-item-head'>
                        <span class='rubric-item-title'>{html_lib.escape(item['construct'])}</span>
                        <span class='rubric-item-badge'>{html_lib.escape(item['status'])}</span>
                    </div>
                    <div class='rubric-item-desc'>{html_lib.escape(item['focus'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.write(
            "**Structural Sustainability:** Departmental teaching teams maintain the Trio Partnership materials, "
            "institutional or lightweight API quotas keep per-session costs low, and faculty workshops support "
            "cross-STEM adoption."
        )


# =========================================================
# RIGHT IDE & RUN PANE (VS CODE SHELL + LIVE ACE SYNTAX EDITOR)
# =========================================================
def render_right_ide_pane(task: Dict[str, Any]) -> None:
    # Compact Role & Status Strip
    r_col1, r_col2 = st.columns([1.45, 1.55], gap="small")
    with r_col1:
        role_val = st.selectbox(
            "Trio Role Rotation",
            options=list(TRIO_ROLES.keys()),
            index=list(TRIO_ROLES.keys()).index(st.session_state.active_role),
            label_visibility="collapsed",
        )
        if role_val != st.session_state.active_role:
            st.session_state.active_role = role_val
            st.rerun()
    with r_col2:
        st.caption(
            f"**{st.session_state.active_role}:** {TRIO_ROLES[st.session_state.active_role]['focus']}"
        )

    current_buffer = st.session_state.code_buffers.get(task["id"], task["starter_code"])
    rev = st.session_state.ace_rev.get(task["id"], 0)

    # 1-2) Realistic VS Code Window Title Bar & Menu Bar
    st.markdown(
        f"""
        <div class='vscode-window-shell'>
            <div class='vscode-titlebar'>
                <div class='vscode-traffic'>
                    <span class='vscode-dot' style='background:#ff5f56;'></span>
                    <span class='vscode-dot' style='background:#ffbd2e;'></span>
                    <span class='vscode-dot' style='background:#27c93f;'></span>
                    <span style='margin-left:8px; color:#e5e7eb !important;'>{html_lib.escape(task['function_name'])}.py — logic-bridge — Visual Studio Code</span>
                </div>
                <div class='vscode-win-controls'>
                    <span>—</span><span>□</span><span>✕</span>
                </div>
            </div>
            <div class='vscode-menubar'>
                <span>File</span><span>Edit</span><span>Selection</span><span>View</span>
                <span>Go</span><span>Run</span><span>Terminal</span><span>Help</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 3) VS Code Tab Bar + Embedded Triangular Play Icon (▶) & Subtle Reset Icon (↺)
    tab_col, run_icon_col, reset_icon_col = st.columns([0.80, 0.10, 0.10], gap="small")
    with tab_col:
        st.markdown(
            f"""
            <div class='vscode-tabbar-strip'>
                <div class='vscode-tab-active'>
                    <span class='py-badge-icon'>PY</span>
                    <span>{html_lib.escape(task['function_name'])}.py</span>
                    <span class='vscode-unsaved-dot'></span>
                </div>
                <span style='font-size:0.72rem; color:#cbd5e1 !important; font-family:"JetBrains Mono",monospace;'>Run Python File (RAM Only) →</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with run_icon_col:
        if st.button(
            "▶",
            key=f"vscode_run_btn_{task['id']}",
            type="primary",
            help="Run Python File (RAM Only)",
            use_container_width=True,
        ):
            latest_code = st.session_state.code_buffers.get(task["id"], current_buffer)
            res = evaluate_task_in_ram(latest_code, task)
            st.session_state.task_feedback[task["id"]] = res
            if res["ok"] and task["id"] not in st.session_state.completed_tasks:
                st.session_state.completed_tasks.append(task["id"])
            st.rerun()
    with reset_icon_col:
        if st.button(
            "↺",
            key=f"vscode_reset_btn_{task['id']}",
            help="Reset starter code in RAM",
            use_container_width=True,
        ):
            st.session_state.code_buffers[task["id"]] = task["starter_code"]
            st.session_state.ace_rev[task["id"]] = rev + 1
            st.session_state.task_feedback.pop(task["id"], None)
            st.rerun()

    # 4) Breadcrumb Row
    st.markdown(
        f"""
        <div class='vscode-breadcrumb'>
            logic-bridge &gt; tasks &gt; {html_lib.escape(task['function_name'])}.py
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 5-6) Narrow Activity Bar + Live Python Syntax-Highlighted Ace Editor (with built-in gutter)
    act_col, ed_col = st.columns([0.07, 0.93], gap="small")
    with act_col:
        st.markdown(
            """
            <div class='vscode-activity-bar'>
                <div class='vscode-act-group'>
                    <div class='vscode-act-active' title='Explorer'>
                        <svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                            <path d='M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z'></path>
                            <polyline points='14 2 14 8 20 8'></polyline>
                        </svg>
                    </div>
                    <div title='Search'>
                        <svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                            <circle cx='11' cy='11' r='8'></circle>
                            <line x1='21' y1='21' x2='16.65' y2='16.65'></line>
                        </svg>
                    </div>
                    <div title='Source Control'>
                        <svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                            <line x1='6' y1='3' x2='6' y2='15'></line>
                            <circle cx='18' cy='6' r='3'></circle>
                            <circle cx='6' cy='18' r='3'></circle>
                            <path d='M18 9a9 9 0 0 1-9 9'></path>
                        </svg>
                    </div>
                    <div title='Run and Debug'>
                        <svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                            <polygon points='5 3 19 12 5 21 5 3'></polygon>
                        </svg>
                    </div>
                    <div title='Extensions'>
                        <svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                            <rect x='3' y='3' width='7' height='7'></rect>
                            <rect x='14' y='3' width='7' height='7'></rect>
                            <rect x='14' y='14' width='7' height='7'></rect>
                            <rect x='3' y='14' width='7' height='7'></rect>
                        </svg>
                    </div>
                </div>
                <div title='Settings'>
                    <svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                        <circle cx='12' cy='12' r='3'></circle>
                        <path d='M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z'></path>
                    </svg>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ed_col:
        edited_code = st_ace(
            value=current_buffer,
            language="python",
            theme="tomorrow_night",
            keybinding="vscode",
            font_size=14,
            tab_size=4,
            show_gutter=True,
            show_print_margin=False,
            wrap=False,
            auto_update=True,
            height=318,
            key=f"ace_editor_{task['id']}_{rev}",
        )
        if edited_code is not None:
            st.session_state.code_buffers[task["id"]] = edited_code
        else:
            edited_code = current_buffer

    # 7) Bottom Terminal Panel Tabs + Scrollable Console Output
    st.markdown(
        """
        <div class='vscode-terminal-tabs'>
            <div>
                <span style='margin-right:14px;'>PROBLEMS</span>
                <span style='margin-right:14px;'>OUTPUT</span>
                <span style='margin-right:14px;'>DEBUG CONSOLE</span>
                <span class='vscode-term-tab-active'>TERMINAL</span>
            </div>
            <span>python · ram-sandbox</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    console_box = st.container(height=165, border=True)
    with console_box:
        feedback = st.session_state.task_feedback.get(task["id"])
        if not feedback:
            st.markdown(
                f"<div class='vscode-terminal-prompt'><span class='ps-prefix'>PS C:\\logic-bridge&gt;</span> python -m pytest {html_lib.escape(task['function_name'])}.py<br>"
                f"Ready: <code>{html_lib.escape(task['function_name'])}</code> · Public examples: "
                f"{html_lib.escape(', '.join(str(t['input']) for t in task['public_tests']))} · Click ▶ in toolbar to run</div>",
                unsafe_allow_html=True,
            )
        else:
            if feedback.get("ok"):
                st.markdown(
                    f"<div class='ok-callout'>✓ {html_lib.escape(feedback['message'])} ({feedback['passed']}/{feedback['total']} passed)</div>",
                    unsafe_allow_html=True,
                )
            elif feedback.get("callout"):
                l1, l2 = feedback["callout"]
                st.markdown(
                    f"<div class='amber-callout'><b>{html_lib.escape(l1)}</b><br>{html_lib.escape(l2)}</div>",
                    unsafe_allow_html=True,
                )

            if feedback.get("traceback"):
                st.code(feedback["traceback"], language="text")

            if feedback.get("details"):
                st.table(
                    [
                        {
                            "Scope": d["Scope"],
                            "Input": d["Input"],
                            "Expected": d["Expected"],
                            "Actual": d["Actual"],
                            "Result": d["Result"],
                        }
                        for d in feedback["details"]
                    ]
                )

            if feedback.get("trace"):
                st.markdown(
                    "<div class='vscode-terminal-prompt'><span class='ps-prefix'>&gt;&gt;&gt;</span> <b>Variable / Call Trace (RAM):</b><br>"
                    + "<br>".join(html_lib.escape(line) for line in feedback["trace"])
                    + "</div>",
                    unsafe_allow_html=True,
                )

    # 8-9) Blue VS Code Status Bar + Subtle Non-Interactive Desktop Dock Strip
    active_lines = max(1, len(edited_code.splitlines()))
    st.markdown(
        f"""
        <div class='vscode-statusbar'>
            <div>
                <span>⎇ main*</span>
                <span style='margin-left:10px;'>⊗ 0  ⚠ 0</span>
            </div>
            <div>
                <span>Python 3.12</span>
                <span style='margin-left:10px;'>Spaces: 4</span>
                <span style='margin-left:10px;'>UTF-8</span>
                <span style='margin-left:10px;'>LF</span>
                <span style='margin-left:10px;'>Ln {active_lines}, Col 1</span>
                <span style='margin-left:10px;'>RAM-Only · Zero Disk Write</span>
            </div>
        </div>
        <div class='desktop-dock-strip'>
            <div class='dock-icons'>
                <span>⊞</span>
                <span>🔍</span>
                <span class='dock-pill-vs'>VS</span>
                <span>&gt;_</span>
                <span>🌐</span>
            </div>
            <div>Zero-Data Sandbox · Session RAM Only · 21:39</div>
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

    task = get_task_by_id(st.session_state.selected_task_id)
    render_top_header()

    if st.session_state.show_overview:
        render_overview_landing()
        return

    render_top_stage_rail(task)

    # Main Split-Pane Workbench: Left Scaffold Pane (36%) | Right IDE & Run Pane (64%)
    left_pane, right_pane = st.columns([0.36, 0.64], gap="medium")

    with left_pane:
        scaffold_box = st.container(height=640, border=True)
        with scaffold_box:
            if st.session_state.view_mode == "Instructor":
                render_instructor_left_pane()
            else:
                curr_stage = st.session_state.stage
                if curr_stage == "Think":
                    render_student_think_stage(task)
                elif curr_stage == "Pair":
                    render_student_pair_stage(task)
                elif curr_stage == "GenAI Support":
                    render_student_genai_stage(task)
                elif curr_stage == "Audit":
                    render_student_audit_stage(task)
                elif curr_stage == "Reflect":
                    render_student_reflect_stage(task)
                else:
                    render_student_think_stage(task)

    with right_pane:
        ide_box = st.container(height=640, border=True)
        with ide_box:
            render_right_ide_pane(task)


if __name__ == "__main__":
    main()
