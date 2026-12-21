from __future__ import annotations

import ast
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import operator
import os
from pathlib import Path
import random
import re
import signal
import threading
import time
from typing import Any, Dict, Generator, List, Tuple
import uuid

import pandas as pd
import requests
import streamlit as st
from streamlit_ace import st_ace


# =========================================================
# PAGE CONFIG & COMPLIANCE SETTINGS
# =========================================================
st.set_page_config(
    page_title="Logic Bridge Lab",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

TEACHER_PASSCODE = "MIT1120"

# =========================================================
# VISUAL DESIGN SYSTEM (Color-Coded Zones, Monitor Bezel & Desktop Launch Animation)
# =========================================================
st.markdown(
    """
    <style>
    /* Global Typography & Hero Header */
    .hero-container {
        padding: 1.35rem 1.6rem;
        border-radius: 16px;
        background: linear-gradient(125deg, #111936 0%, #1E2D6B 55%, #2D1F5E 100%);
        border: 1px solid #4C6EF5;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.45);
        margin-bottom: 1rem;
    }
    .hero-eyebrow {
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        background: rgba(92, 124, 250, 0.25);
        border: 1px solid #748FFC;
        color: #DBE4FF;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 0.45rem;
    }
    .hero-title {
        font-size: 2.15rem;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0 0 0.35rem 0;
        line-height: 1.15;
    }
    .hero-subtitle {
        font-size: 1.02rem;
        color: #CBD5E1;
        margin: 0;
        line-height: 1.45;
    }

    /* Compact Header for Subpages */
    .compact-header {
        padding: 0.85rem 1.2rem;
        border-radius: 12px;
        background: linear-gradient(90deg, #141C38 0%, #1E2A5E 100%);
        border-left: 5px solid #5C7CFA;
        border-top: 1px solid #2C3A73;
        border-right: 1px solid #2C3A73;
        border-bottom: 1px solid #2C3A73;
        margin-bottom: 0.85rem;
    }

    /* =========================================================
       REALISTIC COMPUTER MONITOR BEZEL & STAND FOR CODE LAB IDE
       ========================================================= */
    /* Target the specific Streamlit container holding the IDE */
    div[data-testid="stVerticalBlock"]:has(> div.element-container .monitor-anchor) {
        background: linear-gradient(180deg, #0D111C 0%, #111827 100%);
        border: 14px solid #1E2433;
        outline: 2px solid #475569;
        border-radius: 22px 22px 14px 14px;
        padding: 0 18px 20px 18px !important;
        box-shadow:
            0 25px 60px rgba(0, 0, 0, 0.75),
            inset 0 0 0 1px rgba(255, 255, 255, 0.08);
        position: relative;
        margin-top: 0.4rem;
        animation: ideScreenReveal 0.65s cubic-bezier(0.16, 1, 0.3, 1);
    }

    @keyframes ideScreenReveal {
        0% {
            opacity: 0.25;
            transform: scale(0.96);
        }
        100% {
            opacity: 1;
            transform: scale(1);
        }
    }

    /* OS Window Top Bar inside the Monitor */
    .monitor-os-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: linear-gradient(90deg, #161B26 0%, #1F2636 50%, #161B26 100%);
        margin: 0 -18px 12px -18px;
        padding: 9px 16px;
        border-bottom: 1px solid #2E374D;
        border-radius: 8px 8px 0 0;
    }
    .mac-dots {
        display: flex;
        align-items: center;
        gap: 7px;
    }
    .mac-dot {
        width: 11px;
        height: 11px;
        border-radius: 50%;
        display: inline-block;
    }
    .mac-red { background: #FF5F56; border: 1px solid #E0443E; }
    .mac-yellow { background: #FFBD2E; border: 1px solid #DEA123; }
    .mac-green { background: #27C93F; border: 1px solid #1AAB29; }

    .os-window-title {
        color: #CBD5E1;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 0.8rem;
        font-weight: 600;
        background: rgba(15, 23, 42, 0.7);
        padding: 3px 14px;
        border-radius: 6px;
        border: 1px solid #334155;
    }
    .os-status-pills {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 0.74rem;
        color: #94A3B8;
        font-weight: 600;
    }

    /* Metallic Monitor Chin, Neck & Base Stand */
    .monitor-hardware-chin {
        width: calc(100% + 28px);
        margin-left: -14px;
        height: 30px;
        background: linear-gradient(180deg, #CBD5E1 0%, #94A3B8 100%);
        border-radius: 0 0 18px 18px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #334155;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.45);
        border-top: 1px solid #E2E8F0;
    }
    .monitor-stand-neck {
        width: 130px;
        height: 44px;
        margin: 0 auto;
        background: linear-gradient(90deg, #64748B 0%, #CBD5E1 50%, #64748B 100%);
        clip-path: polygon(12% 0%, 88% 0%, 100% 100%, 0% 100%);
        box-shadow: inset 0 6px 12px rgba(15, 23, 42, 0.35);
    }
    .monitor-stand-base {
        width: 290px;
        height: 12px;
        margin: 0 auto 14px auto;
        background: linear-gradient(180deg, #E2E8F0 0%, #94A3B8 100%);
        border-radius: 6px 6px 3px 3px;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.6);
    }

    /* =========================================================
       DESKTOP TO IDE LAUNCH OVERLAY ANIMATION (NON-BLOCKING)
       ========================================================= */
    .desktop-boot-overlay {
        position: fixed;
        inset: 0;
        z-index: 999999;
        background: radial-gradient(circle at 25% 25%, #1E3A8A 0%, #0F172A 55%, #090D16 100%);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        pointer-events: none;
        animation: overlayFadeOut 0.55s ease-in-out 2.55s forwards;
    }
    @keyframes overlayFadeOut {
        0% { opacity: 1; visibility: visible; }
        100% { opacity: 0; visibility: hidden; }
    }

    .desktop-topbar {
        display: flex;
        justify-content: space-between;
        padding: 8px 20px;
        background: rgba(15, 23, 42, 0.65);
        backdrop-filter: blur(10px);
        color: #E2E8F0;
        font-size: 0.82rem;
        font-weight: 600;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }

    .desktop-center-stage {
        position: relative;
        flex: 1;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    /* Expanding IDE Splash Window */
    .ide-launch-window {
        width: 540px;
        max-width: 88vw;
        background: #161B26;
        border: 2px solid #5C7CFA;
        border-radius: 16px;
        padding: 24px 28px;
        box-shadow: 0 24px 70px rgba(0, 0, 0, 0.85);
        text-align: center;
        opacity: 0;
        transform: scale(0.25) translateY(160px);
        animation: windowPopOpen 0.75s cubic-bezier(0.16, 1, 0.3, 1) 1.45s forwards;
    }
    @keyframes windowPopOpen {
        0% { opacity: 0; transform: scale(0.25) translateY(160px); }
        100% { opacity: 1; transform: scale(1) translateY(0); }
    }

    /* Bottom macOS-style Dock */
    .desktop-dock-wrap {
        display: flex;
        justify-content: center;
        padding-bottom: 26px;
        position: relative;
    }
    .desktop-dock {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 12px 22px;
        background: rgba(30, 41, 59, 0.72);
        backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 22px;
        box-shadow: 0 14px 35px rgba(0, 0, 0, 0.6);
    }
    .dock-icon {
        width: 56px;
        height: 56px;
        border-radius: 14px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 0.72rem;
        color: #FFFFFF;
        position: relative;
    }
    .dock-finder { background: linear-gradient(135deg, #38BDF8, #0284C7); }
    .dock-term { background: linear-gradient(135deg, #334155, #0F172A); border: 1px solid #64748B; }
    .dock-vscode {
        background: linear-gradient(135deg, #2563EB, #1D4ED8);
        box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.7);
        animation: iconClickBounce 0.55s ease 1.05s forwards;
    }
    .dock-pycharm {
        background: linear-gradient(135deg, #10B981 0%, #EAB308 100%);
        color: #0F172A;
    }
    .dock-ai { background: linear-gradient(135deg, #9333EA, #4F46E5); }

    @keyframes iconClickBounce {
        0% { transform: scale(1); }
        35% { transform: scale(0.84); box-shadow: 0 0 0 14px rgba(96, 165, 250, 0); }
        70% { transform: scale(1.16) translateY(-8px); }
        100% { transform: scale(1.06) translateY(-4px); }
    }

    /* Animated Mouse Cursor moving onto VS Code / PyCharm */
    .virtual-cursor {
        position: fixed;
        width: 26px;
        height: 26px;
        z-index: 1000000;
        left: 68%;
        top: 62%;
        animation: cursorMoveAndClick 1.35s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }
    @keyframes cursorMoveAndClick {
        0% { left: 72%; top: 55%; transform: scale(1); }
        72% { left: calc(50% - 10px); top: calc(100% - 62px); transform: scale(1); }
        85% { left: calc(50% - 10px); top: calc(100% - 62px); transform: scale(0.78); }
        100% { left: calc(50% - 10px); top: calc(100% - 62px); transform: scale(1); }
    }

    /* Stage Color-Coded Banners */
    .stage-banner-think {
        padding: 0.9rem 1.15rem;
        border-radius: 12px;
        background: linear-gradient(90deg, rgba(59, 130, 246, 0.18) 0%, rgba(30, 58, 138, 0.28) 100%);
        border-left: 6px solid #3B82F6;
        border: 1px solid rgba(59, 130, 246, 0.4);
        margin-bottom: 0.85rem;
    }
    .stage-banner-pair {
        padding: 0.9rem 1.15rem;
        border-radius: 12px;
        background: linear-gradient(90deg, rgba(6, 182, 212, 0.18) 0%, rgba(21, 94, 117, 0.28) 100%);
        border-left: 6px solid #06B6D4;
        border: 1px solid rgba(6, 182, 212, 0.4);
        margin-bottom: 0.85rem;
    }
    .stage-banner-genai {
        padding: 0.9rem 1.15rem;
        border-radius: 12px;
        background: linear-gradient(90deg, rgba(168, 85, 247, 0.18) 0%, rgba(88, 28, 135, 0.28) 100%);
        border-left: 6px solid #A855F7;
        border: 1px solid rgba(168, 85, 247, 0.4);
        margin-bottom: 0.85rem;
    }
    .stage-banner-audit {
        padding: 0.9rem 1.15rem;
        border-radius: 12px;
        background: linear-gradient(90deg, rgba(245, 158, 11, 0.18) 0%, rgba(120, 53, 15, 0.28) 100%);
        border-left: 6px solid #F59E0B;
        border: 1px solid rgba(245, 158, 11, 0.4);
        margin-bottom: 0.85rem;
    }
    .stage-banner-reflect {
        padding: 0.9rem 1.15rem;
        border-radius: 12px;
        background: linear-gradient(90deg, rgba(16, 185, 129, 0.18) 0%, rgba(6, 78, 59, 0.28) 100%);
        border-left: 6px solid #10B981;
        border: 1px solid rgba(16, 185, 129, 0.4);
        margin-bottom: 0.85rem;
    }

    /* IDE Column Zone Headers */
    .zone-header-blue {
        padding: 0.45rem 0.75rem;
        border-radius: 8px;
        background: rgba(59, 130, 246, 0.16);
        border-left: 4px solid #3B82F6;
        color: #93C5FD;
        font-weight: 700;
        font-size: 0.84rem;
        margin-bottom: 0.55rem;
    }
    .zone-header-slate {
        padding: 0.45rem 0.75rem;
        border-radius: 8px;
        background: rgba(16, 185, 129, 0.14);
        border-left: 4px solid #10B981;
        color: #6EE7B7;
        font-weight: 700;
        font-size: 0.84rem;
        margin-bottom: 0.55rem;
    }
    .zone-header-purple {
        padding: 0.45rem 0.75rem;
        border-radius: 8px;
        background: rgba(168, 85, 247, 0.16);
        border-left: 4px solid #A855F7;
        color: #D8B4FE;
        font-weight: 700;
        font-size: 0.84rem;
        margin-bottom: 0.55rem;
    }

    /* Pillar & Feature Cards */
    .pillar-card {
        padding: 1rem 1.1rem;
        border-radius: 14px;
        background: #131A2E;
        border: 1px solid #2A365C;
        height: 100%;
    }
    .pillar-icon {
        font-size: 1.65rem;
        margin-bottom: 0.35rem;
    }
    .pillar-title {
        font-size: 1.02rem;
        font-weight: 700;
        color: #F8FAFC;
        margin-bottom: 0.3rem;
    }
    .pillar-desc {
        font-size: 0.86rem;
        color: #94A3B8;
        line-height: 1.4;
    }

    /* Quick-Start Visual Tiles */
    .step-tile {
        padding: 0.85rem 0.95rem;
        border-radius: 12px;
        background: #141B30;
        border: 1px solid #2D3A66;
        height: 100%;
    }
    .step-pill {
        display: inline-block;
        padding: 0.14rem 0.52rem;
        border-radius: 6px;
        font-size: 0.74rem;
        font-weight: 800;
        color: #FFFFFF;
        margin-bottom: 0.4rem;
    }

    /* Existing Status & Studio Cards */
    .mini-tag {
        display: inline-block;
        padding: 0.16rem 0.52rem;
        border-radius: 999px;
        background: #E8EDFF;
        color: #1E2A78;
        font-size: 0.75rem;
        font-weight: 700;
        margin-left: 0.3rem;
    }
    .panel-box {
        padding: 0.85rem 1rem;
        border-radius: 12px;
        background: #151C32;
        color: #F0F2F6;
        border: 1px solid #2C3863;
        margin-bottom: 0.75rem;
    }
    .step-box {
        padding: 0.55rem 0.75rem;
        border-radius: 8px;
        background: #13192C;
        color: #E2E8F0;
        border: 1px solid #29355C;
        margin-bottom: 0.4rem;
        font-size: 0.86rem;
    }
    .status-good {
        padding: 0.75rem 1rem;
        border-radius: 10px;
        background: #0F291E;
        color: #E8F5E9;
        border: 1px solid #2B7A4B;
        border-left: 5px solid #10B981;
        margin-bottom: 0.6rem;
    }
    .status-warn {
        padding: 0.75rem 1rem;
        border-radius: 10px;
        background: #2B210D;
        color: #FFF8E1;
        border: 1px solid #A47C1B;
        border-left: 5px solid #F59E0B;
        margin-bottom: 0.6rem;
    }
    .status-bad {
        padding: 0.75rem 1rem;
        border-radius: 10px;
        background: #2B1316;
        color: #FFEBEE;
        border: 1px solid #B04B4B;
        border-left: 5px solid #EF4444;
        margin-bottom: 0.6rem;
    }
    .muted {
        color: #94A3B8;
        font-size: 0.86rem;
    }
    .explorer-item {
        padding: 0.5rem 0.7rem;
        border-radius: 8px;
        border: 1px solid #29355C;
        background: #111629;
        color: #F0F2F6;
        margin-bottom: 0.4rem;
        font-size: 0.86rem;
    }
    .assistant-card {
        padding: 0.75rem;
        border-radius: 10px;
        border: 1px solid #39436F;
        background: #141C33;
        color: #F0F2F6;
        margin-bottom: 0.5rem;
    }
    .assistant-card-green {
        padding: 0.75rem;
        border-radius: 10px;
        border: 1px solid #10B981;
        background: #102A20;
        color: #E8F5E9;
        margin-bottom: 0.5rem;
    }
    .studio-banner {
        padding: 0.85rem 1rem;
        border-radius: 12px;
        background: linear-gradient(135deg, #1E1B4B 0%, #312E81 55%, #4C1D95 100%);
        border: 1px solid #8B5CF6;
        color: #F8FAFC;
        margin-bottom: 0.7rem;
        box-shadow: 0 4px 14px rgba(76, 29, 149, 0.35);
    }
    .model-badge {
        display: inline-block;
        padding: 0.15rem 0.55rem;
        border-radius: 999px;
        background: rgba(167, 139, 250, 0.22);
        border: 1px solid #A78BFA;
        color: #EDE9FE;
        font-size: 0.74rem;
        font-weight: 700;
        margin-right: 0.3rem;
    }
    div[data-testid="stFormSubmitButton"] > button {
        min-height: 2.75rem !important;
        font-size: 1rem !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# STORAGE & FLAGSHIP REASONING MODEL PRESETS
# =========================================================
DATA_DIR = Path("data")
SUBMISSION_FILE = DATA_DIR / "submissions.jsonl"
CHAT_THREADS_FILE = DATA_DIR / "ai_chat_threads.json"

AI_PROVIDER_PRESETS = {
    "OpenAI (GPT-4o / o3-mini)": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o",
        "badge": "OpenAI GPT-4o Flagship",
    },
    "DeepSeek Reasoning (DeepSeek-R1)": {
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-reasoner",
        "badge": "DeepSeek-R1 Chain-of-Thought",
    },
    "Alibaba Qwen Max / QwQ (DashScope)": {
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": "qwen-max",
        "badge": "Qwen-Max Flagship",
    },
    "Anthropic Claude (via OpenAI-Compatible Proxy)": {
        "base_url": "https://api.anthropic.com/v1",
        "model": "claude-3-7-sonnet-latest",
        "badge": "Claude 3.7 Sonnet",
    },
    "Google Gemini (via OpenAI-Compatible Endpoint)": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.5-pro",
        "badge": "Gemini 2.5 Pro",
    },
    "Custom OpenAI-Compatible Endpoint": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o",
        "badge": "Custom Enterprise LLM",
    },
}

# =========================================================
# PROJECT CONSTANTS
# =========================================================
PROJECT_TITLE = "Logic Bridge Lab"
PROJECT_TAGLINE = (
    "Bridge mathematical reasoning into executable Python code—using Socratic AI without surrendering human thinking."
)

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
    "print": print,
    "enumerate": enumerate,
}

BLOCKED_NAMES = {
    "open", "exec", "eval", "compile", "input", "__import__",
    "globals", "locals", "vars", "dir", "getattr", "setattr",
    "delattr", "help", "quit", "exit", "os", "sys",
    "subprocess", "pathlib", "shutil", "memoryview", "breakpoint",
}

KNOWLEDGE_LIBRARY = {
    "modulo": {
        "title": "Modulo (%)",
        "body": "Use `a % b` to get the remainder. Replacing `(a, b)` with `(b, a % b)` reduces GCD step by step.",
        "example": "12 % 8  # returns 4\na, b = b, a % b",
        "pro_tip": "Math invariant: gcd(a, b) == gcd(b, a % b) always holds until b reaches 0.",
    },
    "while_loop": {
        "title": "while loop",
        "body": "Repeats until a condition becomes False. Ideal when the exact number of iterations is unknown.",
        "example": "while b != 0:\n    a, b = b, a % b\nreturn a",
        "pro_tip": "Ensure loop variables shrink each step to prevent infinite loops.",
    },
    "function_reuse": {
        "title": "Function Reuse",
        "body": "Call your helper `gcd(a, b)` inside a new function instead of rewriting the loop.",
        "example": "def simplify_fraction(a, b):\n    g = gcd(a, b)",
        "pro_tip": "Modular code (DRY) isolates bugs and simplifies testing.",
    },
    "edge_cases": {
        "title": "Edge Cases (Guard Clause)",
        "body": "Check invalid inputs (`b == 0`) at the very top of your function before running division.",
        "example": "if b == 0:\n    return 'Undefined'",
        "pro_tip": "Guard clauses prevent ZeroDivisionError before helper functions execute.",
    },
    "tuple_return": {
        "title": "Tuple Return & //",
        "body": "Return two integers as `(num, den)` using integer division `//`.",
        "example": "return (a // g, b // g)",
        "pro_tip": "`8 / 4` produces `2.0` (float), whereas `8 // 4` produces `2` (int).",
    },
    "testing": {
        "title": "Testing Mindset",
        "body": "Test normal pairs, coprime pairs, and boundary values like `0`—not just visible examples.",
        "example": "# Normal: (8, 12) -> (2, 3)\n# Edge: (9, 0) -> 9",
        "pro_tip": "Hidden tests check `a < b`, `a == b`, and `b == 0`.",
    },
    "debugging": {
        "title": "Debugging Strategy",
        "body": "Compare Expected vs. Actual: check return type (`tuple` vs `list`), `None` returns, or `//` vs `/`.",
        "example": "# Did you write `return` instead of `print`?",
        "pro_tip": "Hand-tracing small inputs like `(8, 12)` catches 90% of logic bugs.",
    },
}

MISSIONS = [
    {
        "id": "gcd",
        "title": "Mission 1: Build gcd(a, b)",
        "goal": "Return the greatest common divisor of two integers using the Euclidean Algorithm.",
        "starter_code": """def gcd(a, b):
    # TODO: use the Euclidean Algorithm
    pass
""",
        "function_name": "gcd",
        "public_tests": [
            {"input": (8, 12), "expected": 4},
            {"input": (7, 13), "expected": 1},
        ],
        "hidden_tests": [
            {"input": (24, 18), "expected": 6},
            {"input": (9, 0), "expected": 9},
        ],
        "unlocks": ["modulo", "while_loop", "testing"],
        "hints": [
            "Use a `while` loop that continues until `b == 0`.",
            "Inside the loop, update both variables simultaneously: `a, b = b, a % b`.",
            "When the loop ends (`b == 0`), `a` holds the greatest common divisor—remember to `return a`.",
        ],
        "common_mistakes": [
            "Updating `a = b` and `b = a % b` sequentially instead of simultaneously.",
            "Using division `/` instead of remainder `%`.",
            "Returning `b` (which is 0) instead of `a` at the end.",
        ],
    },
    {
        "id": "simplify_fraction",
        "title": "Mission 2: Build simplify_fraction(a, b)",
        "goal": "Return a simplified fraction as an integer tuple `(numerator, denominator)`.",
        "starter_code": """def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a

def simplify_fraction(a, b):
    # TODO: return a simplified fraction as (num, den)
    pass
""",
        "function_name": "simplify_fraction",
        "public_tests": [
            {"input": (8, 12), "expected": (2, 3)},
            {"input": (7, 13), "expected": (7, 13)},
        ],
        "hidden_tests": [
            {"input": (12, 18), "expected": (2, 3)},
            {"input": (10, 5), "expected": (2, 1)},
        ],
        "unlocks": ["function_reuse", "tuple_return", "debugging"],
        "hints": [
            "First compute `g = gcd(a, b)` using the helper function above.",
            "Divide both `a` and `b` by `g` using integer division `//`.",
            "Return the result as a tuple: `return (a // g, b // g)`.",
        ],
        "common_mistakes": [
            "Returning a list `[num, den]` instead of a tuple `(num, den)`.",
            "Using single slash `/` (producing floats like `2.0`) instead of `//`.",
            "Forgetting to divide both numerator and denominator by `gcd(a, b)`.",
        ],
    },
    {
        "id": "safe_simplify_fraction",
        "title": "Mission 3: Handle edge cases",
        "goal": "Return `'Undefined'` if denominator `b == 0`; otherwise return a simplified tuple.",
        "starter_code": """def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a

def safe_simplify_fraction(a, b):
    # TODO: if denominator is 0, return "Undefined"
    # otherwise return a simplified tuple
    pass
""",
        "function_name": "safe_simplify_fraction",
        "public_tests": [
            {"input": (5, 0), "expected": "Undefined"},
            {"input": (8, 12), "expected": (2, 3)},
        ],
        "hidden_tests": [
            {"input": (7, 13), "expected": (7, 13)},
            {"input": (10, 5), "expected": (2, 1)},
        ],
        "unlocks": ["edge_cases", "testing"],
        "hints": [
            "Check the denominator `b` at the very beginning of the function.",
            "If `b == 0`, immediately return `'Undefined'`.",
            "Otherwise, compute `g = gcd(a, b)` and return `(a // g, b // g)`.",
        ],
        "common_mistakes": [
            "Checking `b == 0` too late (causing ZeroDivisionError).",
            "Printing `'Undefined'` instead of returning the string `'Undefined'`.",
            "Forgetting to return a tuple for normal cases.",
        ],
    },
]

PAGES = [
    "1. Home",
    "2. Learning Workspace",
    "3. Teacher Dashboard",
]


# =========================================================
# VISUAL FLOW DIAGRAM & DESKTOP BOOT ANIMATION HELPERS
# =========================================================
def render_learning_loop_svg() -> None:
    """Renders a crisp, color-coded horizontal 5-stage workflow diagram using single-line HTML Flexbox."""
    flow_html = (
        "<div style='display:flex; align-items:stretch; justify-content:space-between; gap:10px; "
        "background:#0F1629; padding:16px; border-radius:14px; border:1px solid #2A365C; overflow-x:auto; margin:6px 0 14px 0;'>"
        "<div style='flex:1; min-width:165px; background:#172554; border:2px solid #3B82F6; border-radius:12px; padding:12px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:8px;'>"
        "<span style='background:#3B82F6; color:#FFF; font-weight:800; font-size:12px; width:24px; height:24px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>1</span>"
        "<span style='color:#93C5FD; font-weight:800; font-size:15px;'>THINK</span></div>"
        "<div style='color:#E2E8F0; font-size:12.5px; margin-bottom:4px;'>Articulate math logic</div>"
        "<div style='color:#94A3B8; font-size:11.5px; margin-bottom:10px;'>Unlocks IDE Blueprint</div>"
        "<span style='background:#1D4ED8; color:#DBEAFE; font-size:10.5px; font-weight:700; padding:3px 8px; border-radius:5px;'>Human First</span>"
        "</div>"
        "<div style='display:flex; align-items:center; color:#64748B; font-size:20px; font-weight:bold;'>➔</div>"
        "<div style='flex:1; min-width:165px; background:#083344; border:2px solid #06B6D4; border-radius:12px; padding:12px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:8px;'>"
        "<span style='background:#06B6D4; color:#FFF; font-weight:800; font-size:12px; width:24px; height:24px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>2</span>"
        "<span style='color:#67E8F9; font-weight:800; font-size:15px;'>PAIR</span></div>"
        "<div style='color:#E2E8F0; font-size:12.5px; margin-bottom:4px;'>Draft pseudocode</div>"
        "<div style='color:#94A3B8; font-size:11.5px; margin-bottom:10px;'>Plan edge-case tests</div>"
        "<span style='background:#0E7490; color:#CFFAFE; font-size:10.5px; font-weight:700; padding:3px 8px; border-radius:5px;'>Peer Alignment</span>"
        "</div>"
        "<div style='display:flex; align-items:center; color:#64748B; font-size:20px; font-weight:bold;'>➔</div>"
        "<div style='flex:1; min-width:170px; background:#2E1065; border:2px solid #A855F7; border-radius:12px; padding:12px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:8px;'>"
        "<span style='background:#A855F7; color:#FFF; font-weight:800; font-size:12px; width:24px; height:24px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>3</span>"
        "<span style='color:#D8B4FE; font-weight:800; font-size:15px;'>GENAI LAB</span></div>"
        "<div style='color:#E2E8F0; font-size:12.5px; margin-bottom:4px;'>Code &amp; CoT AI Studio</div>"
        "<div style='color:#94A3B8; font-size:11.5px; margin-bottom:10px;'>Socratic hints, no dumps</div>"
        "<span style='background:#6B21A8; color:#F3E8FF; font-size:10.5px; font-weight:700; padding:3px 8px; border-radius:5px;'>Guided Scaffolding</span>"
        "</div>"
        "<div style='display:flex; align-items:center; color:#64748B; font-size:20px; font-weight:bold;'>➔</div>"
        "<div style='flex:1; min-width:165px; background:#451A03; border:2px solid #F59E0B; border-radius:12px; padding:12px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:8px;'>"
        "<span style='background:#F59E0B; color:#FFF; font-weight:800; font-size:12px; width:24px; height:24px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>4</span>"
        "<span style='color:#FCD34D; font-weight:800; font-size:15px;'>AUDIT</span></div>"
        "<div style='color:#E2E8F0; font-size:12.5px; margin-bottom:4px;'>Verify AI reasoning</div>"
        "<div style='color:#94A3B8; font-size:11.5px; margin-bottom:10px;'>Check b==0 &amp; types</div>"
        "<span style='background:#B45309; color:#FEF3C7; font-size:10.5px; font-weight:700; padding:3px 8px; border-radius:5px;'>Critical Evaluation</span>"
        "</div>"
        "<div style='display:flex; align-items:center; color:#64748B; font-size:20px; font-weight:bold;'>➔</div>"
        "<div style='flex:1; min-width:165px; background:#064E3B; border:2px solid #10B981; border-radius:12px; padding:12px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:8px;'>"
        "<span style='background:#10B981; color:#FFF; font-weight:800; font-size:12px; width:24px; height:24px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>5</span>"
        "<span style='color:#6EE7B7; font-weight:800; font-size:15px;'>REFLECT</span></div>"
        "<div style='color:#E2E8F0; font-size:12.5px; margin-bottom:4px;'>Human vs. AI boundary</div>"
        "<div style='color:#94A3B8; font-size:11.5px; margin-bottom:10px;'>Archive anonymous log</div>"
        "<span style='background:#047857; color:#D1FAE5; font-size:10.5px; font-weight:700; padding:3px 8px; border-radius:5px;'>Metacognition</span>"
        "</div>"
        "</div>"
    )
    st.markdown(flow_html, unsafe_allow_html=True)


def render_desktop_launch_transition() -> None:
    """Renders a 2.6-second simulated OS desktop animation where a cursor clicks VS Code / PyCharm and expands the IDE."""
    boot_html = (
        "<div class='desktop-boot-overlay'>"
        "<div class='desktop-topbar'>"
        "<div> &nbsp;<b>LogicBridge OS</b> &nbsp;·&nbsp; Desktop Environment</div>"
        "<div>Wi-Fi 100% &nbsp;·&nbsp; Python 3.12 Ready &nbsp;·&nbsp; STEM Sandbox</div>"
        "</div>"
        "<div class='desktop-center-stage'>"
        "<div class='ide-launch-window'>"
        "<div style='font-size:2.2rem; margin-bottom:8px;'>💻 + 🐍</div>"
        "<div style='font-size:1.25rem; font-weight:800; color:#F8FAFC; margin-bottom:4px;'>Launching Logic Bridge IDE...</div>"
        "<div style='font-size:0.86rem; color:#93C5FD; margin-bottom:14px;'>Initializing PyCharm / VS Code Python Sandbox &amp; AI Studio</div>"
        "<div style='height:6px; width:100%; background:#1E293B; border-radius:999px; overflow:hidden;'>"
        "<div style='height:100%; width:100%; background:linear-gradient(90deg, #3B82F6, #10B981);'></div>"
        "</div>"
        "</div>"
        "</div>"
        "<div class='desktop-dock-wrap'>"
        "<div class='desktop-dock'>"
        "<div class='dock-icon dock-finder'>😊<span style='font-size:9px; margin-top:2px;'>Finder</span></div>"
        "<div class='dock-icon dock-term'>&gt;_<span style='font-size:9px; margin-top:2px;'>Terminal</span></div>"
        "<div class='dock-icon dock-vscode'>VS<span style='font-size:9px; margin-top:2px;'>VS Code</span></div>"
        "<div class='dock-icon dock-pycharm'>PC<span style='font-size:9px; margin-top:2px;'>PyCharm</span></div>"
        "<div class='dock-icon dock-ai'>✨<span style='font-size:9px; margin-top:2px;'>AI Studio</span></div>"
        "</div>"
        "</div>"
        "<div class='virtual-cursor'>"
        "<svg width='26' height='26' viewBox='0 0 24 24' fill='#FFFFFF' stroke='#0F172A' stroke-width='2'>"
        "<path d='M4 2L20 11L12 14L9 22L4 2Z'/>"
        "</svg>"
        "</div>"
        "</div>"
    )
    st.markdown(boot_html, unsafe_allow_html=True)


# =========================================================
# SECRETS & API CONFIG LOADER
# =========================================================
def get_configured_ai_credentials() -> Tuple[str, str, str]:
    secret_key = ""
    secret_url = ""
    secret_model = ""
    try:
        secret_key = st.secrets.get("AI_API_KEY", "")
        secret_url = st.secrets.get("AI_BASE_URL", "")
        secret_model = st.secrets.get("AI_MODEL", "")
    except Exception:
        pass

    api_key = (
        st.session_state.get("user_ai_api_key", "").strip()
        or secret_key
        or os.getenv("AI_API_KEY", "")
    ).strip()
    base_url = (
        st.session_state.get("user_ai_base_url", "").strip()
        or secret_url
        or os.getenv("AI_BASE_URL", "https://api.openai.com/v1")
    ).strip().rstrip("/")
    model = (
        st.session_state.get("user_ai_model", "").strip()
        or secret_model
        or os.getenv("AI_MODEL", "gpt-4o")
    ).strip()
    return api_key, base_url, model


def get_active_engine_label() -> str:
    api_key, _, model = get_configured_ai_credentials()
    if api_key:
        return f"Verified LLM Engine · {model}"
    return "Symbolic Math & AST Diagnostic Engine (Local Mode)"


# =========================================================
# PERSISTENT MULTI-THREAD CHAT STORAGE
# =========================================================
def ensure_storage() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not SUBMISSION_FILE.exists():
        SUBMISSION_FILE.touch()
    if not CHAT_THREADS_FILE.exists():
        CHAT_THREADS_FILE.write_text("{}", encoding="utf-8")


def load_saved_threads_from_disk() -> Dict[str, Any]:
    ensure_storage()
    try:
        raw = CHAT_THREADS_FILE.read_text(encoding="utf-8").strip()
        return json.loads(raw) if raw else {}
    except Exception:
        return {}


def save_threads_to_disk(threads: Dict[str, Any]) -> None:
    ensure_storage()
    try:
        CHAT_THREADS_FILE.write_text(
            json.dumps(threads, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


def create_new_chat_thread(mission_id: str, title: str | None = None) -> str:
    tid = f"chat_{uuid.uuid4().hex[:8]}"
    stamp = datetime.now(timezone.utc).strftime("%H:%M")
    st.session_state.ai_threads[tid] = {
        "id": tid,
        "mission_id": mission_id,
        "title": title or f"Session ({stamp})",
        "updated_at": now_utc_str(),
        "messages": [],
    }
    st.session_state.active_thread_by_mission[mission_id] = tid
    save_threads_to_disk(st.session_state.ai_threads)
    return tid


def get_or_create_active_thread(mission_id: str) -> Dict[str, Any]:
    threads = st.session_state.ai_threads
    active_id = st.session_state.active_thread_by_mission.get(mission_id)
    if active_id and active_id in threads:
        return threads[active_id]

    mission_threads = [t for t in threads.values() if t.get("mission_id") == mission_id]
    if mission_threads:
        mission_threads.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
        chosen = mission_threads[0]
        st.session_state.active_thread_by_mission[mission_id] = chosen["id"]
        return chosen

    new_id = create_new_chat_thread(mission_id)
    return threads[new_id]


def auto_title_thread_if_default(thread: Dict[str, Any], first_user_msg: str) -> None:
    if thread["title"].startswith("Session ("):
        short_title = first_user_msg.strip().replace("\n", " ")[:36]
        if len(first_user_msg.strip()) > 36:
            short_title += "..."
        thread["title"] = short_title or thread["title"]


def export_thread_markdown(thread: Dict[str, Any], mission: Dict[str, Any]) -> str:
    lines = [
        f"# Logic Bridge AI Studio Transcript — {thread['title']}",
        f"- **Mission:** {mission['title']}",
        f"- **Last Updated (UTC):** {thread.get('updated_at', '')}",
        "",
        "---",
        "",
    ]
    for msg in thread.get("messages", []):
        speaker = "Student" if msg.get("role") == "user" else "Logic Bridge AI Agent"
        lines.append(f"### {speaker}")
        if msg.get("thinking"):
            lines.append("> **Thinking Process:**")
            for step in msg["thinking"]:
                lines.append(f"> - {step}")
            lines.append("")
        lines.append(msg.get("content", ""))
        lines.append("")
    return "\n".join(lines)


# =========================================================
# PRIVACY & COMPLIANCE HELPERS
# =========================================================
def is_valid_anonymous_id(raw_id: str) -> Tuple[bool, str]:
    cleaned = raw_id.strip()
    if not cleaned:
        return True, ""
    if "@" in cleaned:
        return False, "Privacy Guard: Do not enter an email address. Use a random code (e.g., MIT_01)."
    if re.search(r"(^|[^0-9])\d{7,8}([^0-9]|$)", cleaned):
        return False, "Privacy Guard: Do not enter a Student ID. Use a random code (e.g., MIT_01)."
    if len(cleaned) > 25:
        return False, "Keep your anonymous code under 25 characters (e.g., MIT_01)."
    return True, ""


def now_utc_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def load_submissions() -> List[Dict[str, Any]]:
    ensure_storage()
    rows: List[Dict[str, Any]] = []
    with SUBMISSION_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except Exception:
                    pass
    return rows


def append_submission(record: Dict[str, Any]) -> None:
    ensure_storage()
    with SUBMISSION_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")


def clear_all_submissions() -> None:
    ensure_storage()
    SUBMISSION_FILE.write_text("", encoding="utf-8")


def get_mission_by_id(mission_id: str) -> Dict[str, Any]:
    for mission in MISSIONS:
        if mission["id"] == mission_id:
            return mission
    return MISSIONS[0]


def get_unlock_source_label(concept_key: str) -> str:
    sources = []
    for idx, m in enumerate(MISSIONS, start=1):
        if concept_key in m["unlocks"]:
            sources.append(f"Mission {idx}")
    return " or ".join(sources) if sources else "Code Missions"


def check_result_match(result: Any, expected: Any) -> Tuple[bool, str]:
    if result is None:
        return False, "returned_none"
    if isinstance(expected, tuple) and isinstance(result, list):
        return False, "returned_list_instead_of_tuple"
    if isinstance(expected, tuple) and isinstance(result, tuple) and len(result) == 2:
        if any(isinstance(x, float) for x in result):
            return False, "float_division_used"
    return (result == expected), ""


# =========================================================
# EXECUTION TIME LIMIT
# =========================================================
class TimeoutException(BaseException):
    pass


@contextmanager
def time_limit(seconds: int = 2):
    def signal_handler(signum, frame):
        raise TimeoutException("Code execution timed out (possible infinite loop).")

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


# =========================================================
# DOMAIN-LOCKED AI AGENT ENGINE WITH CHAIN-OF-THOUGHT TRACE
# =========================================================
OFF_TOPIC_PATTERNS = re.compile(
    r"(calligraphy|cat avatar|sales manual|marketing copy|poem|essay|recipe|cook|horoscope|zodiac|tarot|fortune|feng shui|bazi|"
    r"travel guide|gossip|celebrity|dating|weight loss|movie|song lyrics|weather|who is|"
    r"生辰八字|八字|算命|算卦|占卜|风水|塔罗|运势|星座|毛笔字|画一只|猫猫头像|销售手册|汽车销售|写一首诗|写作文|周报|日报|"
    r"旅游攻略|菜谱|做饭|八卦|明星|小说|情感|恋爱|减肥|天气|是谁)",
    re.IGNORECASE,
)

MATH_CODE_ANCHORS = re.compile(
    r"(math|code|coding|program|python|c\+\+|java|javascript|typescript|rust|go|sql|html|css|algorithm|function|loop|while|for|if|else|elif|"
    r"print|return|def|pass|class|import|lambda|yield|break|continue|input|len|range|type|int|str|float|bool|variable|string|integer|boolean|"
    r"parameter|argument|scope|operator|array|list|tuple|dict|set|tree|graph|heap|stack|queue|hash|sort|search|dp|dynamic programming|greedy|recursion|induction|"
    r"gcd|lcm|fraction|modulo|remainder|quotient|divisor|prime|factor|matrix|vector|calculus|integral|derivative|limit|probability|statistics|proof|theorem|"
    r"equation|inequality|polynomial|logarithm|complexity|big o|syntax|debug|error|bug|exception|compile|runtime|editor|mission|elaborate|explain|"
    r"[a-zA-Z_]\w*\s*\(\s*\)|"
    r"数学|编程|代码|程序|函数|循环|算法|复杂度|欧几里得|公约数|公倍数|分数|化简|余数|整除|素数|质数|方程|微积分|导数|积分|概率|矩阵|向量|证明|定理|归纳|递归|报错|调试|编辑器|\d+\s*[\+\-\*/%\^=]\s*\d+)",
    re.IGNORECASE,
)


def is_obviously_off_topic(user_msg: str, has_live_llm: bool = False) -> bool:
    cleaned = user_msg.strip()
    if not cleaned:
        return False
    if OFF_TOPIC_PATTERNS.search(cleaned):
        return True
    if not has_live_llm and not MATH_CODE_ANCHORS.search(cleaned):
        return True
    return False


def try_eval_simple_arithmetic(user_msg: str) -> str | None:
    cleaned = user_msg.strip()
    cleaned = re.sub(r"[=\?？\s]+$", "", cleaned)
    if not re.fullmatch(r"[0-9\+\-\*/%\(\)\.\s\^]+", cleaned):
        return None
    expr = cleaned.replace("^", "**")
    if not any(op in expr for op in ["+", "-", "*", "/", "%"]):
        return None

    allowed_ops = {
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
        if isinstance(node, ast.BinOp) and type(node.op) in allowed_ops:
            left_val = _eval(node.left)
            right_val = _eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(right_val) > 1000:
                raise ValueError("Exponent too large")
            return allowed_ops[type(node.op)](left_val, right_val)
        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed_ops:
            return allowed_ops[type(node.op)](_eval(node.operand))
        raise ValueError("Unsupported expression")

    try:
        tree = ast.parse(expr, mode="eval")
        result = _eval(tree)
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return f"🧮 **Exact Symbolic Evaluation:** `{cleaned} = {result}`"
    except Exception:
        return None


def inspect_student_code(code: str, mission: Dict[str, Any]) -> Dict[str, Any]:
    info: Dict[str, Any] = {
        "is_unstarted": code.strip() == mission["starter_code"].strip(),
        "syntax_error": None,
        "has_import": False,
        "uses_print_no_return": False,
        "sequential_overwrite": False,
        "returns_b": False,
        "has_modulo": False,
        "uses_true_div": False,
        "returns_list": False,
        "checks_b_zero": False,
        "line_count": len(code.strip().splitlines()),
    }
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        info["syntax_error"] = f"line {e.lineno}: {e.msg}"
        return info

    target_fn = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            info["has_import"] = True
        if isinstance(node, ast.FunctionDef) and node.name == mission["function_name"]:
            target_fn = node

    if target_fn is None:
        return info
    if len(target_fn.body) == 1 and isinstance(target_fn.body[0], ast.Pass):
        info["is_unstarted"] = True
        return info

    has_return = False
    has_print = False
    for node in ast.walk(target_fn):
        if isinstance(node, ast.Return) and node.value is not None:
            has_return = True
            if isinstance(node.value, ast.Name) and node.value.id == "b":
                info["returns_b"] = True
            if isinstance(node.value, ast.List):
                info["returns_list"] = True
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print":
            has_print = True
        if isinstance(node, ast.While):
            for i in range(len(node.body) - 1):
                s1, s2 = node.body[i], node.body[i + 1]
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
                    info["sequential_overwrite"] = True
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Mod):
                info["has_modulo"] = True
            if isinstance(node.op, ast.Div):
                info["uses_true_div"] = True
        if isinstance(node, ast.Compare):
            for comp in node.comparators:
                if isinstance(comp, ast.Constant) and comp.value == 0:
                    info["checks_b_zero"] = True

    if has_print and not has_return:
        info["uses_print_no_return"] = True
    return info


def build_agent_reasoning_steps(
    user_msg: str,
    mission: Dict[str, Any],
    code: str,
    feedback: Dict[str, Any] | None,
    has_live_llm: bool,
    model_name: str,
) -> List[str]:
    diag = inspect_student_code(code, mission)
    socratic = st.session_state.get("socratic_guard_mode", True)

    step1 = (
        f"**1. Domain & Intent Verification:** Confirmed query belongs to Mathematics / Computer Science "
        f"(`{len(user_msg.strip())} chars`). Routing to `{model_name if has_live_llm else 'Symbolic Math + AST Engine'}`."
    )

    if diag["syntax_error"]:
        code_obs = f"Detected Python SyntaxError at `{diag['syntax_error']}` across {diag['line_count']} lines."
    elif diag["is_unstarted"]:
        code_obs = f"Function `{mission['function_name']}()` currently contains starter `pass` stub."
    else:
        flags = []
        if diag["uses_print_no_return"]:
            flags.append("uses `print()` without `return`")
        if diag["sequential_overwrite"]:
            flags.append("sequential `a = b; b = a % b` overwrite")
        if diag["uses_true_div"]:
            flags.append("uses float division `/` instead of `//`")
        if diag["returns_list"]:
            flags.append("returns `list` instead of `tuple`")
        if diag["has_modulo"]:
            flags.append("uses modulo `%`")
        if diag["checks_b_zero"]:
            flags.append("checks `b == 0` guard")
        obs_detail = ", ".join(flags) if flags else "valid AST structure parsed"
        code_obs = f"Inspected `{mission['function_name']}()` ({diag['line_count']} lines): {obs_detail}."

    step2 = f"**2. Live Workspace & AST Context Scan:** {code_obs}"

    if feedback:
        test_obs = f"Latest sandbox score: `{feedback.get('passed')}/{feedback.get('total')}` tests passed."
    else:
        test_obs = "Sandbox tests not executed yet for current edit."

    pedagogy_obs = (
        "Socratic Guardrail ON (guiding step-by-step without dumping full mission answers)."
        if socratic
        else "Deep Explanation Mode ON (full mathematical & algorithmic breakdown)."
    )
    step3 = f"**3. Pedagogical Synthesis:** {test_obs} Applying {pedagogy_obs}"

    return [step1, step2, step3]


def build_domain_locked_system_prompt(
    mission: Dict[str, Any],
    code: str,
    feedback: Dict[str, Any] | None,
    socratic_guard: bool,
) -> str:
    think_notes = (st.session_state.think_math or st.session_state.think_python).strip() or "(Not written yet)"
    pair_notes = st.session_state.pair_pseudocode.strip() or "(Not written yet)"
    fb_summary = (
        f"Passed {feedback.get('passed')}/{feedback.get('total')} tests. Message: {feedback.get('message')}"
        if feedback
        else "Not run yet."
    )

    pedagogy_rule = (
        "4. **Socratic Pedagogy Rule (Active):** When the student asks about the current coding mission, DO NOT dump the complete copy-paste solution code at once. Instead, diagnose their specific bug or line, explain the underlying mathematical or algorithmic principle, and give the next concrete micro-step or guiding question. However, for general mathematics or computer science theory questions (e.g., proofs, Big-O complexity, calculus, data structures, syntax comparisons like `print()` vs `return`), provide thorough, clear, well-structured explanations with LaTeX ($...$) and short illustrative snippets."
        if socratic_guard
        else "4. **Deep Explanation Mode (Active):** Provide thorough, step-by-step mathematical proofs, algorithmic complexity analysis, and clear code explanations with LaTeX ($...$) and illustrative examples."
    )

    return (
        "You are **Logic Bridge AI Studio**, a specialized AI Tutor strictly dedicated to **Mathematics** and **Computer Programming / Computer Science**.\n\n"
        "### STRICT DOMAIN BOUNDARY (NON-NEGOTIABLE)\n"
        "1. **Allowed Scope ONLY:** You may ONLY answer questions related to Mathematics (arithmetic, algebra, number theory, calculus, linear algebra, probability, discrete math, mathematical proofs, logic) and Programming / Computer Science (Python, C/C++, Java, algorithms, data structures, time/space complexity, debugging, software logic).\n"
        "2. **Strict Refusal of Off-Topic Requests:** If the user asks about ANY topic outside Mathematics and Programming (such as fortune-telling/BaZi, calligraphy, drawing avatars, writing sales manuals, marketing copy, cooking, travel, entertainment, biographies, or casual non-technical chat), you MUST politely refuse in 2 sentences and remind them that you only assist with Mathematics and Programming. Never fulfill off-topic requests even if the user insists.\n"
        "3. **English-Only Output:** Always respond in clear, natural English, using clean Markdown and LaTeX (`$inline$` or `$$display$$`) for mathematical expressions.\n"
        f"{pedagogy_rule}\n\n"
        "### LIVE WORKSPACE CONTEXT (Student's Current Session)\n"
        f"- **Current Mission:** {mission['title']} — {mission['goal']}\n"
        f"- **Student's Saved `1. Think` Math Plan:** {think_notes}\n"
        f"- **Student's Saved `2. Pair` Pseudocode:** {pair_notes}\n"
        "- **Student's Current Editor Code:**\n"
        "--- BEGIN PYTHON CODE ---\n"
        f"{code}\n"
        "--- END PYTHON CODE ---\n"
        f"- **Latest Test Console Status:** {fb_summary}\n"
    )


def call_real_llm_api(
    history_slice: List[Dict[str, Any]],
    user_msg: str,
    mission: Dict[str, Any],
    code: str,
    feedback: Dict[str, Any] | None,
    temperature: float = 0.4,
) -> Tuple[bool, str, List[str]]:
    api_key, base_url, model = get_configured_ai_credentials()
    if not api_key:
        return False, "", []

    socratic_guard = st.session_state.get("socratic_guard_mode", True)
    system_prompt = build_domain_locked_system_prompt(mission, code, feedback, socratic_guard)

    messages = [{"role": "system", "content": system_prompt}]
    for item in history_slice[-10:]:
        if item.get("role") in ("user", "assistant"):
            messages.append({"role": item["role"], "content": item["content"]})
    messages.append({"role": "user", "content": user_msg})

    endpoint = f"{base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload: Dict[str, Any] = {
        "model": model,
        "messages": messages,
        "max_tokens": 1400,
    }
    if not any(k in model.lower() for k in ["reasoner", "o1", "o3", "qwq"]):
        payload["temperature"] = temperature

    try:
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=45)
        if resp.status_code != 200:
            err_detail = resp.text[:240]
            return True, (
                f"⚠️ **AI API Error ({resp.status_code}):** Please verify your API Key, Base URL, or Model name in the sidebar.\n\n"
                f"`{err_detail}`"
            ), []
        data = resp.json()
        choice_msg = data["choices"][0]["message"]
        content = choice_msg.get("content", "").strip()
        raw_reasoning = choice_msg.get("reasoning_content", "")
        extra_steps = []
        if raw_reasoning:
            summary_thought = raw_reasoning.strip().replace("\n", " ")[:280]
            extra_steps.append(f"**4. Model Internal Chain-of-Thought:** {summary_thought}...")
        return True, content, extra_steps
    except requests.Timeout:
        return True, "⏳ **Request Timed Out:** The reasoning model took longer than 45s. Please retry.", []
    except Exception as e:
        return True, f"⚠️ **Network Connection Error:** `{e}`", []


def offline_rule_fallback(
    user_msg: str,
    mission: Dict[str, Any],
    code: str,
    feedback: Dict[str, Any] | None,
    alt_variant: bool = False,
) -> str:
    simple_math = try_eval_simple_arithmetic(user_msg)
    if simple_math:
        return (
            f"{simple_math}\n\n"
            "💡 *Tip: Connect an OpenAI (`GPT-4o`), `DeepSeek-R1`, `Qwen-Max`, or `Claude 3.7` API key in the sidebar (`AI Engine Settings`) for unrestricted multi-turn reasoning.*"
        )

    q = user_msg.strip().lower()
    diag = inspect_student_code(code, mission)
    mid = mission["id"]

    if re.search(r"(write|give|show|solve|do).*(whole|entire|full|complete|all|code|solution|answer|it for me)", q):
        return (
            "🛡️ **Socratic Guardrail:** I cannot write the complete solution for you, because building the logic yourself is the core objective of this lab.\n\n"
            f"- **Next Micro-Step:** Focus on `{mission['function_name']}`, write the first guard condition or `while` loop, and click **▶ Run Code** so I can diagnose your progress!"
        )

    if "print" in q:
        if alt_variant:
            return (
                "📘 **Alternative Explanation — `print()` vs. `return`:**\n"
                "- **`print(x)`** writes `x` to standard output (console display) and evaluates to `None`.\n"
                "- **`return x`** passes `x` back as the function's output value so automated tests can verify it.\n"
                "- **Example:** `def f(): print(4)` displays `4` on screen, but `f() == 4` evaluates to `False` because `f()` returns `None`."
            )
        return (
            "📘 **What `print()` Means in Python:**\n"
            "- **`print(value)`** displays text or values on the screen (console) for humans to read, and always returns `None`.\n"
            "- **Important Lab Tip (`print` vs. `return`):** Automated test cases in this lab check the value **returned** by your function (`return result`), not what is printed on screen. If you only use `print()`, your function returns `None` and fails the tests!"
        )

    if "return" in q:
        return (
            "📘 **What `return` Means in Python:**\n"
            "- **`return value`** exits the current function immediately and sends `value` back to whoever called the function (including our automated test grader).\n"
            "- Without a `return` statement, a Python function automatically returns `None`."
        )

    if re.search(r"\bdef\b", q):
        return (
            "📘 **What `def` Means in Python:**\n"
            "- **`def function_name(params):`** defines a reusable function. Everything indented underneath belongs to that function's body."
        )

    if any(k in q for k in ["modulo", "%", "remainder"]):
        return (
            "📘 **Modulo Operator (`%`) in Python:**\n"
            "- **`a % b`** returns the remainder when `a` is divided by `b` (for example, `12 % 8 == 4`).\n"
            "- In the Euclidean Algorithm, `a, b = b, a % b` shrinks the pair while preserving $\\gcd(a, b)$."
        )

    if "//" in q or "integer division" in q or "floor division" in q:
        return (
            "📘 **Integer Division (`//`) vs. True Division (`/`):**\n"
            "- **`8 // 4`** returns the integer `2` (`int`), whereas **`8 / 4`** returns `2.0` (`float`).\n"
            "- Use `//` when simplifying fractions so `(a // g, b // g)` returns a tuple of integers."
        )

    if any(k in q for k in ["complexity", "big o", "log", "euclid", "algorithm", "proof"]):
        return (
            "📐 **Euclidean Algorithm Principle & Complexity Analysis:**\n"
            "1. **Mathematical Invariance:** $\\gcd(a, b) = \\gcd(b, a \\bmod b)$ holds for all integers $b \\neq 0$.\n"
            "2. **Time Complexity $O(\\log(\\min(a, b)))$:** Every two modulo iterations reduce the larger argument by at least half (with consecutive Fibonacci numbers representing the worst-case input), so even 10-digit integers finish in under 50 steps.\n\n"
            "💡 *Tip: Configure `GPT-4o`, `DeepSeek-R1`, `Qwen-Max`, or `Claude 3.7` in the sidebar (`AI Engine Settings`) to ask unrestricted multi-turn math & programming questions!*"
        )

    if any(k in q for k in ["induction", "recursion", "while", "loop", "convert", "iteration"]):
        return (
            "🔁 **Translating Mathematical Induction / Recursion into a Loop:**\n"
            "- **Recurrence Relation:** $f(a, b) = f(b, a \\bmod b)$ with base case $f(a, 0) = a$.\n"
            "- **Tail-Recursion Elimination:** Because the recursive step occurs at the very end, it translates directly into `while b != 0:` with simultaneous assignment `a, b = b, a % b`, reducing auxiliary space from $O(\\log n)$ to $O(1)$."
        )

    if diag["syntax_error"]:
        return f"🔎 **Syntax Diagnosis:** Python detected a syntax error at **{diag['syntax_error']}**. Check for a missing colon `:`, unmatched parentheses `()`, or inconsistent 4-space indentation."

    if diag["uses_print_no_return"]:
        return "💡 **Classic Bug Spotted:** You used `print(...)` inside your function, which displays text on screen but returns `None` to the test runner. Replace `print(...)` with `return ...`."

    if mid == "gcd" and not diag["is_unstarted"]:
        if diag["sequential_overwrite"]:
            return "⚠️ **Variable Overwrite Warning:** Executing `a = b` first overwrites `a` before `b = a % b` runs, turning `b` into `b % b == 0`. Use simultaneous assignment: `a, b = b, a % b`."
        if diag["returns_b"]:
            return "🤔 When `while b != 0:` terminates, `b` is always `0`. Which variable holds the last non-zero remainder?"

    if feedback and not feedback.get("ok"):
        return f"🔍 **Test Console Diagnosis:** {feedback.get('message')}\n\nTrace your variables step by step on the failing input `(a, b)` right before the `return` statement."

    return (
        f"🤖 **Symbolic Math & AST Diagnostic Mode Active** (No API key configured yet).\n\n"
        f"- **Current Mission (`{mission['function_name']}`):** Edit the starter code in the editor and click **▶ Run Code** for live AST and test diagnostics.\n"
        "- **Connect Flagship Reasoning Models:** Enter an **OpenAI (`GPT-4o`)**, **DeepSeek (`DeepSeek-R1`)**, **Qwen (`Qwen-Max`)**, or **Claude 3.7** API key in the left sidebar under **`🤖 AI Engine Settings`**!"
    )


def generate_assistant_reply_with_trace(
    history_slice: List[Dict[str, Any]],
    user_msg: str,
    mission: Dict[str, Any],
    code: str,
    feedback: Dict[str, Any] | None,
    regenerate: bool = False,
) -> Tuple[str, List[str], str]:
    api_key, _, model_name = get_configured_ai_credentials()
    has_live_llm = bool(api_key)
    engine_badge = model_name if has_live_llm else "Symbolic Math & AST Engine"

    if is_obviously_off_topic(user_msg, has_live_llm=has_live_llm):
        steps = [
            "**1. Domain Guardrail Triggered:** Detected non-technical / off-topic keywords outside Mathematics & Computer Science.",
            "**2. Policy Action:** Declined request per strict STEM academic scope boundary.",
        ]
        refusal = (
            "🚫 **Domain Scope Notice:** I am a specialized AI Agent exclusively for **Mathematics and Programming**. "
            "I cannot answer questions about fortune-telling, personal profiles, lifestyle topics, or non-technical subjects.\n\n"
            "Feel free to ask me any **mathematical proof, arithmetic/calculus problem, algorithm design, or Python/C++/Java debugging** question!"
        )
        return refusal, steps, engine_badge

    steps = build_agent_reasoning_steps(user_msg, mission, code, feedback, has_live_llm, model_name)

    if has_live_llm:
        temp = 0.75 if regenerate else 0.4
        _, llm_reply, extra_steps = call_real_llm_api(
            history_slice, user_msg, mission, code, feedback, temperature=temp
        )
        return llm_reply, steps + extra_steps, engine_badge

    reply = offline_rule_fallback(user_msg, mission, code, feedback, alt_variant=regenerate)
    return reply, steps, engine_badge


def stream_text_tokens(text: str) -> Generator[str, None, None]:
    tokens = re.findall(r"\S+\s*", text)
    for tok in tokens:
        yield tok
        time.sleep(0.015)


# =========================================================
# SESSION
# =========================================================
def init_session() -> None:
    saved_threads = load_saved_threads_from_disk()
    defaults = {
        "page": PAGES[0],
        "group_id": "",
        "class_id": "",
        "student_count": 1,
        "consent_agreed": False,
        "teacher_authenticated": False,
        "confirm_purge": False,
        "ai_provider_choice": "OpenAI (GPT-4o / o3-mini)",
        "user_ai_api_key": "",
        "user_ai_base_url": "https://api.openai.com/v1",
        "user_ai_model": "gpt-4o",
        "socratic_guard_mode": True,
        "ai_studio_open": False,
        "ai_studio_mission_id": MISSIONS[0]["id"],
        "play_desktop_boot": False,
        "desktop_boot_seen": False,
        "think_math": "",
        "think_python": "",
        "pair_pseudocode": "",
        "pair_roles": "",
        "pair_tests": "",
        "genai_reason": "",
        "genai_prompt": "",
        "genai_output": "",
        "genai_use": "",
        "audit_accuracy": False,
        "audit_clarity": False,
        "audit_edge_cases": False,
        "audit_overreliance": False,
        "audit_judgement": "",
        "reflect_helpful": "",
        "reflect_human": "",
        "reflect_next": "",
        "think_done": False,
        "pair_done": False,
        "genai_done": False,
        "audit_done": False,
        "reflect_done": False,
        "selected_mission": MISSIONS[0]["id"],
        "completed_missions": [],
        "unlocked_knowledge": [],
        "mission_feedback": {},
        "hint_levels": {m["id"]: 0 for m in MISSIONS},
        "run_counts": {m["id"]: 0 for m in MISSIONS},
        "code_buffers": {m["id"]: m["starter_code"] for m in MISSIONS},
        "ai_threads": saved_threads,
        "active_thread_by_mission": {},
        "editing_msg_index": None,
        "pending_stream_msg": None,
        "last_submission_message": "",
        "teacher_live_code": "",
        "teacher_checker_mission": MISSIONS[0]["id"],
        "teacher_live_feedback": None,
        "last_checked_mission": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_all_draft_and_lab() -> None:
    st.session_state.group_id = ""
    st.session_state.class_id = ""
    st.session_state.consent_agreed = False
    st.session_state.ai_studio_open = False
    st.session_state.play_desktop_boot = False
    st.session_state.desktop_boot_seen = False
    st.session_state.think_math = ""
    st.session_state.think_python = ""
    st.session_state.pair_pseudocode = ""
    st.session_state.pair_roles = ""
    st.session_state.pair_tests = ""
    st.session_state.genai_reason = ""
    st.session_state.genai_prompt = ""
    st.session_state.genai_output = ""
    st.session_state.genai_use = ""
    st.session_state.audit_accuracy = False
    st.session_state.audit_clarity = False
    st.session_state.audit_edge_cases = False
    st.session_state.audit_overreliance = False
    st.session_state.audit_judgement = ""
    st.session_state.reflect_helpful = ""
    st.session_state.reflect_human = ""
    st.session_state.reflect_next = ""
    st.session_state.think_done = False
    st.session_state.pair_done = False
    st.session_state.genai_done = False
    st.session_state.audit_done = False
    st.session_state.reflect_done = False
    st.session_state.selected_mission = MISSIONS[0]["id"]
    st.session_state.completed_missions = []
    st.session_state.unlocked_knowledge = []
    st.session_state.mission_feedback = {}
    st.session_state.hint_levels = {m["id"]: 0 for m in MISSIONS}
    st.session_state.run_counts = {m["id"]: 0 for m in MISSIONS}
    st.session_state.code_buffers = {m["id"]: m["starter_code"] for m in MISSIONS}
    st.session_state.ai_threads = {}
    st.session_state.active_thread_by_mission = {}
    st.session_state.editing_msg_index = None
    st.session_state.pending_stream_msg = None
    save_threads_to_disk({})
    st.session_state.last_submission_message = ""
    st.session_state.last_checked_mission = None


def current_stage_flags() -> Dict[str, bool]:
    return {
        "think_done": st.session_state.think_done,
        "pair_done": st.session_state.pair_done,
        "genai_done": st.session_state.genai_done,
        "audit_done": st.session_state.audit_done,
        "reflect_done": st.session_state.reflect_done,
    }


def completeness_score() -> str:
    flags = current_stage_flags()
    return f"{sum(flags.values())}/5"


def current_draft_summary() -> Dict[str, Any]:
    flags = current_stage_flags()
    return {
        "group_id": st.session_state.group_id or "Not set",
        "class_id": st.session_state.class_id or "Not set",
        "student_count": st.session_state.student_count,
        "completed_stages": sum(flags.values()),
        "completeness_score": completeness_score(),
        "missions_completed": len(st.session_state.completed_missions),
        "knowledge_unlocked": len(st.session_state.unlocked_knowledge),
    }


def total_ai_dialogue_turns() -> int:
    total = 0
    for thread in st.session_state.ai_threads.values():
        total += sum(1 for m in thread.get("messages", []) if m.get("role") == "user")
    return total


def build_evidence_archive() -> Dict[str, Any]:
    return {
        "compliance": {
            "voluntary_consent_confirmed": st.session_state.consent_agreed,
            "data_purpose": "Anonymous Product Usability & Instructional Design Feedback Only",
        },
        "draft": {
            "group_id": st.session_state.group_id,
            "class_id": st.session_state.class_id,
            "student_count": st.session_state.student_count,
            "think": {
                "math_reasoning": st.session_state.think_math,
                "python_bridge": st.session_state.think_python,
                "done": st.session_state.think_done,
            },
            "pair": {
                "pseudocode": st.session_state.pair_pseudocode,
                "group_roles": st.session_state.pair_roles,
                "test_cases": st.session_state.pair_tests,
                "done": st.session_state.pair_done,
            },
            "genai_support": {
                "reason_for_ai": st.session_state.genai_reason,
                "prompt": st.session_state.genai_prompt,
                "ai_suggestion_summary": st.session_state.genai_output,
                "use_decision": st.session_state.genai_use,
                "done": st.session_state.genai_done,
            },
            "audit": {
                "accuracy_checked": st.session_state.audit_accuracy,
                "clarity_checked": st.session_state.audit_clarity,
                "edge_cases_checked": st.session_state.audit_edge_cases,
                "overreliance_checked": st.session_state.audit_overreliance,
                "final_judgement": st.session_state.audit_judgement,
                "done": st.session_state.audit_done,
            },
            "reflect": {
                "what_ai_helped_with": st.session_state.reflect_helpful,
                "what_required_human_judgement": st.session_state.reflect_human,
                "what_to_improve_next_time": st.session_state.reflect_next,
                "done": st.session_state.reflect_done,
            },
        },
        "code_lab": {
            "completed_missions": st.session_state.completed_missions,
            "unlocked_knowledge": st.session_state.unlocked_knowledge,
            "hints_used": dict(st.session_state.hint_levels),
            "ai_dialogue_turns": total_ai_dialogue_turns(),
            "saved_chat_threads": len(st.session_state.ai_threads),
            "run_counts": dict(st.session_state.run_counts),
            "latest_feedback": st.session_state.mission_feedback,
        },
    }


def build_submission_record() -> Dict[str, Any]:
    flags = current_stage_flags()
    return {
        "timestamp": now_utc_str(),
        "consent_confirmed": st.session_state.consent_agreed,
        "group_id": st.session_state.group_id or "Anonymous",
        "class_id": st.session_state.class_id or "General",
        "student_count": st.session_state.student_count,
        "think_done": flags["think_done"],
        "pair_done": flags["pair_done"],
        "genai_done": flags["genai_done"],
        "audit_done": flags["audit_done"],
        "reflect_done": flags["reflect_done"],
        "completeness_score": completeness_score(),
        "final_judgement": st.session_state.audit_judgement or "Not set",
        "missions_completed": list(st.session_state.completed_missions),
        "unlocked_knowledge": list(st.session_state.unlocked_knowledge),
        "total_hints_used": sum(st.session_state.hint_levels.values()),
        "ai_dialogue_turns": total_ai_dialogue_turns(),
        "total_code_runs": sum(st.session_state.run_counts.values()),
        "evidence_archive": build_evidence_archive(),
    }


def summary_dataframe(records: List[Dict[str, Any]]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame(
            columns=[
                "Time",
                "Consent",
                "Group ID",
                "Class",
                "Students",
                "Think",
                "Pair",
                "GenAI",
                "Audit",
                "Reflect",
                "Progress",
                "Missions",
                "Hints",
                "AI Chats",
                "Runs",
                "Unlocked",
            ]
        )

    rows = []
    for r in records:
        rows.append(
            {
                "Time": r.get("timestamp", ""),
                "Consent": "✅" if r.get("consent_confirmed") else "⚠️",
                "Group ID": r.get("group_id", ""),
                "Class": r.get("class_id", ""),
                "Students": r.get("student_count", ""),
                "Think": "✅" if r.get("think_done") else "",
                "Pair": "✅" if r.get("pair_done") else "",
                "GenAI": "✅" if r.get("genai_done") else "",
                "Audit": "✅" if r.get("audit_done") else "",
                "Reflect": "✅" if r.get("reflect_done") else "",
                "Progress": r.get("completeness_score", ""),
                "Missions": len(r.get("missions_completed", [])),
                "Hints": r.get("total_hints_used", 0),
                "AI Chats": r.get("ai_dialogue_turns", 0),
                "Runs": r.get("total_code_runs", 0),
                "Unlocked": len(r.get("unlocked_knowledge", [])),
            }
        )
    return pd.DataFrame(rows)


# =========================================================
# HARDENED CODE SANDBOX CHECKER
# =========================================================
def validate_ast(tree: ast.AST) -> List[str]:
    errors = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            errors.append("Import statements are not allowed in this code lab.")
        if isinstance(node, ast.Attribute):
            errors.append("Attribute access is not allowed in this code lab.")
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
            errors.append(f"{type(node).__name__} is not allowed here.")
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in BLOCKED_NAMES:
                errors.append(f"The function `{node.func.id}` is not allowed.")
        if isinstance(node, ast.Name):
            if node.id in BLOCKED_NAMES or (node.id.startswith("__") and node.id.endswith("__")):
                errors.append(f"The identifier `{node.id}` is not allowed.")
    return list(set(errors))


def grade_code(code: str, mission: Dict[str, Any]) -> Dict[str, Any]:
    total_tests = len(mission["public_tests"]) + len(mission["hidden_tests"])

    if len(code) > 2500:
        return {
            "ok": False,
            "type": "safety",
            "diag_tag": "safety",
            "level": "error",
            "message": "Code length exceeds the 2,500-character sandbox limit.",
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {
            "ok": False,
            "type": "syntax",
            "diag_tag": "syntax",
            "level": "error",
            "message": f"Syntax error at line {e.lineno}: {e.msg}",
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    ast_errors = validate_ast(tree)
    if ast_errors:
        return {
            "ok": False,
            "type": "safety",
            "diag_tag": "safety",
            "level": "error",
            "message": " | ".join(ast_errors),
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    env = {"__builtins__": SAFE_BUILTINS}

    try:
        with time_limit(2):
            exec(compile(tree, filename="<student_code>", mode="exec"), env, env)
    except TimeoutException as e:
        return {
            "ok": False,
            "type": "timeout",
            "diag_tag": "timeout",
            "level": "error",
            "message": str(e),
            "passed": 0,
            "total": total_tests,
            "details": [],
        }
    except Exception as e:
        return {
            "ok": False,
            "type": "runtime",
            "diag_tag": "runtime",
            "level": "error",
            "message": f"Runtime error while defining your function: {e}",
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    fn = env.get(mission["function_name"])
    if not callable(fn):
        return {
            "ok": False,
            "type": "missing_function",
            "diag_tag": "missing_function",
            "level": "error",
            "message": f"Please define a function named `{mission['function_name']}`.",
            "passed": 0,
            "total": total_tests,
            "details": [],
        }

    all_tests = []
    for t in mission["public_tests"]:
        all_tests.append({**t, "public": True})
    for t in mission["hidden_tests"]:
        all_tests.append({**t, "public": False})

    passed = 0
    details = []
    first_diag_tag = ""

    for test in all_tests:
        args = test["input"]
        expected = test["expected"]
        diag_tag = ""
        try:
            with time_limit(2):
                result = fn(*args)
            ok, diag_tag = check_result_match(result, expected)
        except TimeoutException:
            result = "Timed out"
            ok = False
            diag_tag = "timeout"
        except ZeroDivisionError:
            result = "Error: ZeroDivisionError"
            ok = False
            diag_tag = "zero_division"
        except Exception as e:
            result = f"Error: {e}"
            ok = False
            diag_tag = "runtime_in_call"

        if ok:
            passed += 1
        elif not first_diag_tag and diag_tag:
            first_diag_tag = diag_tag

        details.append(
            {
                "input": args,
                "expected": expected,
                "result": result,
                "ok": ok,
                "public": test["public"],
            }
        )

    success = passed == total_tests

    if success:
        msg = "Excellent! Your code passed all public and hidden tests — new Knowledge Map badges unlocked!"
        level = "correct"
    else:
        public_failed = [d for d in details if d["public"] and not d["ok"]]
        if public_failed:
            f = public_failed[0]
            msg = (
                f"Not quite yet. Public test failed for input {f['input']}. "
                f"Expected {f['expected']} ({type(f['expected']).__name__}), "
                f"but got {f['result']} ({type(f['result']).__name__})."
            )
            level = "partial"
        else:
            msg = "Your code passed the visible tests, but some hidden tests failed. Check edge cases and robustness."
            level = "partial"

    return {
        "ok": success,
        "type": "graded",
        "diag_tag": first_diag_tag,
        "level": level,
        "message": msg,
        "passed": passed,
        "total": total_tests,
        "details": details,
    }


def unlock_for_mission(mission: Dict[str, Any]) -> None:
    if mission["id"] not in st.session_state.completed_missions:
        st.session_state.completed_missions.append(mission["id"])

    for item in mission["unlocks"]:
        if item not in st.session_state.unlocked_knowledge:
            st.session_state.unlocked_knowledge.append(item)


# =========================================================
# PERSISTENT POP-UP AI STUDIO DIALOG (NO FLASH-CLOSE ON RERUN)
# =========================================================
def close_ai_studio_callback() -> None:
    st.session_state.ai_studio_open = False
    st.session_state.editing_msg_index = None


def execute_agent_turn_with_visual_thinking(
    active_thread: Dict[str, Any],
    history_slice: List[Dict[str, Any]],
    user_msg: str,
    mission: Dict[str, Any],
    code: str,
    feedback: Dict[str, Any] | None,
    regenerate: bool = False,
    replace_from_index: int | None = None,
) -> None:
    with st.status("🧠 AI Agent is analyzing your question & code...", expanded=True) as status:
        st.write("🔍 Step 1: Verifying Mathematics & Computer Science domain scope...")
        time.sleep(0.22)
        st.write(f"🧩 Step 2: Inspecting `{mission['function_name']}()` AST structure & sandbox state...")
        time.sleep(0.22)
        st.write("📐 Step 3: Synthesizing step-by-step pedagogical reasoning...")
        reply, thinking_steps, engine_badge = generate_assistant_reply_with_trace(
            history_slice, user_msg, mission, code, feedback, regenerate=regenerate
        )
        status.update(label=f"✅ Reasoning complete ({engine_badge})", state="complete", expanded=False)

    assistant_msg = {
        "role": "assistant",
        "content": reply,
        "thinking": thinking_steps,
        "engine": engine_badge,
        "timestamp": now_utc_str(),
    }

    if replace_from_index is not None:
        active_thread["messages"] = history_slice + [
            {"role": "user", "content": user_msg, "timestamp": now_utc_str()},
            assistant_msg,
        ]
    elif regenerate and len(active_thread["messages"]) >= 2:
        active_thread["messages"][-1] = assistant_msg
    else:
        auto_title_thread_if_default(active_thread, user_msg)
        active_thread["messages"].append({"role": "user", "content": user_msg, "timestamp": now_utc_str()})
        active_thread["messages"].append(assistant_msg)

    active_thread["updated_at"] = now_utc_str()
    save_threads_to_disk(st.session_state.ai_threads)
    st.session_state.pending_stream_msg = (active_thread["id"], len(active_thread["messages"]) - 1)
    st.session_state.ai_studio_open = True


@st.dialog(
    "✨ Logic Bridge AI Studio — Dedicated Math & Code Reasoning Window",
    width="large",
    on_dismiss=close_ai_studio_callback,
)
def open_ai_studio_dialog(mission_id: str) -> None:
    mission = get_mission_by_id(mission_id)
    code = st.session_state.code_buffers[mission["id"]]
    feedback = st.session_state.mission_feedback.get(mission["id"])
    active_thread = get_or_create_active_thread(mission["id"])

    mission_threads = [
        t for t in st.session_state.ai_threads.values() if t.get("mission_id") == mission["id"]
    ]
    mission_threads.sort(key=lambda x: x.get("updated_at", ""), reverse=True)

    api_key_active, _, model_active = get_configured_ai_credentials()
    engine_status = (
        f"🟢 Connected to Flagship Engine: <b>{model_active}</b>"
        if api_key_active
        else "🟡 Symbolic Math & AST Diagnostic Mode (Connect GPT-4o / DeepSeek-R1 / Qwen-Max / Claude 3.7 in Sidebar)"
    )

    st.markdown(
        f"""
        <div class='studio-banner'>
            <div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;'>
                <div>
                    <span class='model-badge'>🧠 Chain-of-Thought Enabled</span>
                    <span class='model-badge'>🔒 STEM Domain-Locked</span>
                    <span class='model-badge'>💾 Auto-Saved Threads</span>
                </div>
                <div style='font-size:0.82rem; color:#DBE4FF;'>{engine_status}</div>
            </div>
            <div style='margin-top:6px; font-size:0.88rem; color:#E2E8F0;'>
                <b>Active Context:</b> {mission['title']} · Live Editor Synced ({len(code.splitlines())} lines)
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tcol1, tcol2, tcol3, tcol4, tcol5 = st.columns([2.4, 1.0, 1.0, 0.85, 0.85])
    with tcol1:
        thread_ids = [t["id"] for t in mission_threads]
        selected_tid = st.selectbox(
            "Saved Conversations",
            options=thread_ids,
            index=thread_ids.index(active_thread["id"]),
            format_func=lambda tid: f"💬 {st.session_state.ai_threads[tid]['title']} ({len(st.session_state.ai_threads[tid]['messages'])} msgs)",
            label_visibility="collapsed",
            key=f"dlg_thread_sel_{mission['id']}",
        )
        if selected_tid != active_thread["id"]:
            st.session_state.active_thread_by_mission[mission["id"]] = selected_tid
            st.session_state.editing_msg_index = None
            st.session_state.ai_studio_open = True
            st.rerun()

    with tcol2:
        if st.button("➕ New", use_container_width=True, key=f"dlg_new_{mission['id']}"):
            create_new_chat_thread(mission["id"])
            st.session_state.editing_msg_index = None
            st.session_state.ai_studio_open = True
            st.rerun()

    with tcol3:
        md_export = export_thread_markdown(active_thread, mission)
        st.download_button(
            "⬇️ .md",
            data=md_export.encode("utf-8"),
            file_name=f"{active_thread['id']}.md",
            mime="text/markdown",
            use_container_width=True,
            key=f"dlg_dl_{active_thread['id']}",
        )

    with tcol4:
        if st.button("🗑️", help="Delete current chat", use_container_width=True, key=f"dlg_del_{active_thread['id']}"):
            del st.session_state.ai_threads[active_thread["id"]]
            st.session_state.active_thread_by_mission.pop(mission["id"], None)
            save_threads_to_disk(st.session_state.ai_threads)
            st.session_state.ai_studio_open = True
            st.rerun()

    with tcol5:
        if st.button("✖ Close", help="Return to Code Lab", use_container_width=True, key=f"dlg_close_{active_thread['id']}"):
            st.session_state.ai_studio_open = False
            st.session_state.editing_msg_index = None
            st.rerun()

    history = active_thread["messages"]
    chat_box = st.container(height=420)

    with chat_box:
        if not history:
            st.info(
                "👋 **Welcome to Logic Bridge AI Studio!**\n\n"
                "Ask any question about **Mathematics** (proofs, number theory, Big-O complexity, calculus) or **Programming** "
                "(Python debugging, recursion, data structures). Every response displays its **Thinking Process** and streams live."
            )
            st.markdown("**✨ Quick-Start Prompts:**")
            qcols = st.columns(3)
            starter_prompts = [
                "Diagnose the Python logic in my current editor",
                "Why is Euclid's GCD complexity O(log min(a, b))?",
                "Explain print() vs return in automated testing",
            ]
            for idx, sp in enumerate(starter_prompts):
                with qcols[idx]:
                    if st.button(f"➕ {sp}", use_container_width=True, key=f"dlg_sp_{active_thread['id']}_{idx}"):
                        execute_agent_turn_with_visual_thinking(
                            active_thread, [], sp, mission, code, feedback
                        )
                        st.rerun()

        for idx, msg in enumerate(history):
            if msg["role"] == "user":
                with st.chat_message("user", avatar="🧑‍💻"):
                    if st.session_state.editing_msg_index == (active_thread["id"], idx):
                        edited_val = st.text_area(
                            "Edit your question",
                            value=msg["content"],
                            height=85,
                            key=f"dlg_edit_box_{active_thread['id']}_{idx}",
                        )
                        ec1, ec2, _ = st.columns([1.2, 1.2, 2.6])
                        with ec1:
                            if st.button("✅ Save & Re-run", type="primary", use_container_width=True, key=f"dlg_save_ed_{active_thread['id']}_{idx}"):
                                cleaned_ed = edited_val.strip()
                                if cleaned_ed:
                                    execute_agent_turn_with_visual_thinking(
                                        active_thread,
                                        history[:idx],
                                        cleaned_ed,
                                        mission,
                                        code,
                                        feedback,
                                        replace_from_index=idx,
                                    )
                                st.session_state.editing_msg_index = None
                                st.session_state.ai_studio_open = True
                                st.rerun()
                        with ec2:
                            if st.button("✖ Cancel", use_container_width=True, key=f"dlg_can_ed_{active_thread['id']}_{idx}"):
                                st.session_state.editing_msg_index = None
                                st.session_state.ai_studio_open = True
                                st.rerun()
                    else:
                        st.markdown(msg["content"])
                        if st.button("✏️ Edit Prompt", key=f"dlg_ed_btn_{active_thread['id']}_{idx}"):
                            st.session_state.editing_msg_index = (active_thread["id"], idx)
                            st.session_state.ai_studio_open = True
                            st.rerun()
            else:
                with st.chat_message("assistant", avatar="🧠"):
                    eng = msg.get("engine", get_active_engine_label())
                    st.caption(f"⚙️ Powered by **{eng}** · {msg.get('timestamp', '')}")

                    if msg.get("thinking"):
                        with st.expander("💭 View Thinking Process (Chain-of-Thought)", expanded=False):
                            for step in msg["thinking"]:
                                st.markdown(f"- {step}")

                    is_pending_stream = st.session_state.pending_stream_msg == (active_thread["id"], idx)
                    if is_pending_stream:
                        st.write_stream(stream_text_tokens(msg["content"]))
                        st.session_state.pending_stream_msg = None
                    else:
                        st.markdown(msg["content"])

                    is_last = idx == len(history) - 1
                    bcol1, bcol2, bcol3, _ = st.columns([1.3, 1.3, 1.5, 1.9])
                    with bcol1:
                        if is_last and idx > 0 and history[idx - 1]["role"] == "user":
                            if st.button("🔄 Regenerate", use_container_width=True, key=f"dlg_regen_{active_thread['id']}_{idx}"):
                                prev_q = history[idx - 1]["content"]
                                execute_agent_turn_with_visual_thinking(
                                    active_thread,
                                    history[: idx - 1],
                                    prev_q,
                                    mission,
                                    code,
                                    feedback,
                                    regenerate=True,
                                )
                                st.rerun()
                    with bcol2:
                        if is_last:
                            if st.button("➡️ Continue", use_container_width=True, key=f"dlg_cont_{active_thread['id']}_{idx}"):
                                cont_q = "Continue your previous explanation with deeper mathematical rigor or the next coding step."
                                execute_agent_turn_with_visual_thinking(
                                    active_thread, history, cont_q, mission, code, feedback
                                )
                                st.rerun()
                    with bcol3:
                        if st.button("📝 Log to 3. GenAI", use_container_width=True, key=f"dlg_log_{active_thread['id']}_{idx}"):
                            prev_q = history[idx - 1]["content"] if idx > 0 and history[idx - 1]["role"] == "user" else ""
                            st.session_state.genai_prompt = prev_q
                            st.session_state.genai_output = msg["content"]
                            st.session_state.genai_done = True
                            st.toast("✅ Saved this exchange to '3. GenAI' tab!")

    with st.form(key=f"dlg_composer_{active_thread['id']}", clear_on_submit=True):
        inp_col, btn_col = st.columns([4.3, 1.2])
        with inp_col:
            user_prompt = st.text_input(
                "Ask a Mathematics or Programming question",
                placeholder="Ask a Math proof, algorithm complexity, or Python debugging question...",
                label_visibility="collapsed",
            )
        with btn_col:
            submitted = st.form_submit_button("➤ Send", type="primary", use_container_width=True)

    if submitted and user_prompt.strip():
        execute_agent_turn_with_visual_thinking(
            active_thread, history, user_prompt.strip(), mission, code, feedback
        )
        st.rerun()


# =========================================================
# RENDER HELPERS
# =========================================================
def render_compact_subpage_header(title: str, subtitle: str, badge_text: str) -> None:
    st.markdown(
        f"""
        <div class='compact-header'>
            <div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;'>
                <div>
                    <div style='font-size:1.35rem; font-weight:800; color:#FFFFFF;'>{title}</div>
                    <div style='font-size:0.88rem; color:#94A3B8;'>{subtitle}</div>
                </div>
                <span class='model-badge'>{badge_text}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def ace_editor(label: str, value: str, key: str, height: int = 310) -> str:
    code = st_ace(
        value=value,
        language="python",
        theme="tomorrow_night_eighties",
        key=key,
        height=height,
        font_size=14,
        tab_size=4,
        show_gutter=True,
        show_print_margin=False,
        wrap=True,
        auto_update=True,
    )
    return code if code is not None else value


def render_feedback_panel(feedback: Dict[str, Any] | None, mission: Dict[str, Any]) -> None:
    shown = st.session_state.hint_levels.get(mission["id"], 0)
    if shown > 0:
        st.markdown("**💡 Guided Hints**")
        for i in range(min(shown, len(mission["hints"]))):
            st.info(f"**Hint {i + 1}:** {mission['hints'][i]}")

    if not feedback:
        if shown == 0:
            st.info("Run your code to see test results and diagnostic feedback.")
        return

    level = feedback.get("level", "partial")
    if level == "correct":
        st.markdown(
            f"<div class='status-good'><b>Status:</b> Correct ✅<br>{feedback['message']}</div>",
            unsafe_allow_html=True,
        )
    elif level == "error":
        st.markdown(
            f"<div class='status-bad'><b>Status:</b> Error ❌<br>{feedback['message']}</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div class='status-warn'><b>Status:</b> Almost there ⚠️<br>{feedback['message']}</div>",
            unsafe_allow_html=True,
        )

    st.markdown(f"**Score:** {feedback['passed']} / {feedback['total']} tests")

    public_rows = []
    for d in feedback.get("details", []):
        if d["public"]:
            public_rows.append(
                {
                    "Input": str(d["input"]),
                    "Expected": str(d["expected"]),
                    "Your Result": str(d["result"]),
                    "Pass": "✅" if d["ok"] else "❌",
                }
            )

    if public_rows:
        st.dataframe(pd.DataFrame(public_rows), use_container_width=True, hide_index=True)


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(f"## 🧠 {PROJECT_TITLE}")
        st.caption("Human-led math reasoning → verified Python code")

        page = st.radio(
            "Navigation",
            PAGES,
            index=PAGES.index(st.session_state.page),
            key="nav_radio_widget",
        )
        if page != st.session_state.page:
            st.session_state.page = page
            st.session_state.ai_studio_open = False
            if page == "2. Learning Workspace" and not st.session_state.desktop_boot_seen:
                st.session_state.play_desktop_boot = True
                st.session_state.desktop_boot_seen = True

        st.markdown("---")
        with st.expander("1️⃣ Step 1: Anonymous Setup", expanded=True):
            if st.button("🎲 Generate Random ID", use_container_width=True):
                st.session_state.group_id = f"MIT_{random.randint(100, 999)}"
                st.rerun()

            raw_group_id = st.text_input(
                "Anonymous Tester / Group ID",
                value=st.session_state.group_id,
                placeholder="e.g., MIT_01",
            )
            id_valid, id_err = is_valid_anonymous_id(raw_group_id)
            if not id_valid:
                st.error(id_err)
            else:
                st.session_state.group_id = raw_group_id.strip()

            st.session_state.class_id = st.text_input(
                "Session / Class Tag",
                value=st.session_state.class_id,
                placeholder="e.g., Tryout_1120",
            )
            st.session_state.student_count = st.number_input(
                "Number of Students",
                min_value=1,
                max_value=10,
                value=int(st.session_state.student_count),
                step=1,
            )

        with st.expander("🤖 AI Engine Settings (Flagship Models)", expanded=False):
            api_key_now, _, model_now = get_configured_ai_credentials()
            if api_key_now:
                st.success(f"🟢 Live Engine: `{model_now}`")
            else:
                st.warning("🟡 Local Symbolic + AST Engine (Add API Key below for GPT-4o / R1 / Qwen-Max)")

            provider = st.selectbox(
                "Flagship Model Provider",
                options=list(AI_PROVIDER_PRESETS.keys()),
                index=list(AI_PROVIDER_PRESETS.keys()).index(st.session_state.ai_provider_choice),
            )
            if provider != st.session_state.ai_provider_choice:
                st.session_state.ai_provider_choice = provider
                st.session_state.user_ai_base_url = AI_PROVIDER_PRESETS[provider]["base_url"]
                st.session_state.user_ai_model = AI_PROVIDER_PRESETS[provider]["model"]
                st.rerun()

            st.session_state.user_ai_api_key = st.text_input(
                "API Key (session-only)",
                value=st.session_state.user_ai_api_key,
                type="password",
                placeholder="sk-...",
            )
            st.session_state.user_ai_base_url = st.text_input(
                "Base URL",
                value=st.session_state.user_ai_base_url,
            )
            st.session_state.user_ai_model = st.text_input(
                "Model ID",
                value=st.session_state.user_ai_model,
            )
            st.session_state.socratic_guard_mode = st.checkbox(
                "Socratic Guardrail (guide without dumping full code)",
                value=st.session_state.socratic_guard_mode,
            )

        st.markdown("---")
        st.markdown("### 📊 Progress & Unlocks")
        flags = current_stage_flags()
        done = sum(flags.values())
        st.progress(done / 5)
        st.write(f"**{done}/5** stages · **{len(st.session_state.completed_missions)}/{len(MISSIONS)}** missions")

        st.write(f"{'✅' if st.session_state.think_done else '🔵'} Think *(Blueprint)*")
        st.write(f"{'✅' if st.session_state.pair_done else '🔵'} Pair *(Pseudocode)*")
        st.write(f"{'✅' if st.session_state.genai_done else '🟣'} GenAI Support")
        st.write(f"{'✅' if st.session_state.audit_done else '🟠'} Audit")
        st.write(f"{'✅' if st.session_state.reflect_done else '🟢'} Reflect")

        st.markdown("---")
        st.markdown("### 💾 Final Save & Submit")
        st.session_state.consent_agreed = st.checkbox(
            "Voluntarily share anonymous session for usability improvement (ungraded).",
            value=st.session_state.consent_agreed,
            key="sidebar_consent_chk",
        )

        can_submit = st.session_state.consent_agreed and id_valid
        if st.button(
            "💾 Submit Progress",
            type="primary",
            use_container_width=True,
            disabled=not can_submit,
        ):
            record = build_submission_record()
            append_submission(record)
            st.session_state.last_submission_message = f"Saved at {record['timestamp']}."
            st.toast(f"✅ {st.session_state.last_submission_message}")

        if st.button("🔄 Reset Current Session", use_container_width=True):
            reset_all_draft_and_lab()
            st.toast("🔄 Session, chat threads, and code workspace reset!")
            st.rerun()


# =========================================================
# PAGES (Visual, Scannable, Color-Coded)
# =========================================================
def render_home() -> None:
    hero_left, hero_right = st.columns([2.4, 1.1], gap="large")
    with hero_left:
        st.markdown(
            f"""
            <div class='hero-container'>
                <div class='hero-eyebrow'>Pedagogy-First AI Coding Sandbox</div>
                <div class='hero-title'>🧠 {PROJECT_TITLE}</div>
                <p class='hero-subtitle'>{PROJECT_TAGLINE}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hero_right:
        summary = current_draft_summary()
        st.markdown(
            f"""
            <div class='panel-box' style='border-top: 4px solid #10B981; margin-bottom: 0.55rem;'>
                <div style='font-size:0.78rem; color:#6EE7B7; font-weight:700; text-transform:uppercase;'>Live Session Snapshot</div>
                <div style='font-size:1.05rem; font-weight:800; margin: 4px 0;'>ID: {summary['group_id']} · {summary['completed_stages']}/5 Stages</div>
                <div class='muted'>Missions: {summary['missions_completed']}/{len(MISSIONS)} · Badges: {summary['knowledge_unlocked']}/{len(KNOWLEDGE_LIBRARY)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🚀 Launch Learning Workspace", type="primary", use_container_width=True):
            st.session_state.page = "2. Learning Workspace"
            st.session_state.play_desktop_boot = True
            st.session_state.desktop_boot_seen = True
            st.rerun()

    st.info(
        "🔒 **100% Anonymous & Ungraded:** Use a random code (e.g., `MIT_01`) in the left sidebar—never enter your real name or Student ID. "
        "💻 Best experienced on a **Laptop / Desktop**."
    )

    st.markdown("### 🗺️ How Logic Bridge Lab Works (5-Stage Learning Loop)")
    render_learning_loop_svg()

    st.markdown("### 🎯 Why This Platform Exists")
    p1, p2, p3 = st.columns(3, gap="medium")
    with p1:
        st.markdown(
            """
            <div class='pillar-card' style='border-top: 4px solid #3B82F6;'>
                <div class='pillar-icon'>🧩</div>
                <div class='pillar-title'>1. Logic Before Syntax</div>
                <div class='pillar-desc'>
                    Students articulate mathematical invariants in <b>Think</b> &amp; <b>Pair</b> first—unlocking a synced <i>Logic Blueprint</i> directly inside the IDE.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p2:
        st.markdown(
            """
            <div class='pillar-card' style='border-top: 4px solid #A855F7;'>
                <div class='pillar-icon'>✨</div>
                <div class='pillar-title'>2. Transparent AI Studio</div>
                <div class='pillar-desc'>
                    Pop-up reasoning studio with visible <b>Chain-of-Thought</b>, AST code diagnostics, and Socratic guardrails that coach without dumping answers.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p3:
        st.markdown(
            """
            <div class='pillar-card' style='border-top: 4px solid #10B981;'>
                <div class='pillar-icon'>🏆</div>
                <div class='pillar-title'>3. Test-Driven Mastery</div>
                <div class='pillar-desc'>
                    Hidden edge-case sandboxes (e.g., <code>b == 0</code>, tuple vs. list) train students to audit AI output and unlock Knowledge Map badges.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### ⚡ 60-Second Quick-Start")
    s1, s2, s3, s4 = st.columns(4, gap="small")
    with s1:
        st.markdown(
            """
            <div class='step-tile'>
                <span class='step-pill' style='background:#3B82F6;'>STEP 1</span><br>
                <b>Anonymous ID</b><br>
                <span class='muted'>Click <b>Generate Random ID</b> in the left sidebar.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            """
            <div class='step-tile'>
                <span class='step-pill' style='background:#06B6D4;'>STEP 2</span><br>
                <b>Save Think &amp; Pair</b><br>
                <span class='muted'>Save math plan &amp; pseudocode to unlock your IDE Blueprint.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            """
            <div class='step-tile'>
                <span class='step-pill' style='background:#A855F7;'>STEP 3</span><br>
                <b>Code + AI Studio</b><br>
                <span class='muted'>Run tests &amp; open <b>✨ AI Studio Window</b> for CoT hints.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s4:
        st.markdown(
            """
            <div class='step-tile'>
                <span class='step-pill' style='background:#10B981;'>STEP 4</span><br>
                <b>Audit &amp; Submit</b><br>
                <span class='muted'>Complete <b>Audit</b> &amp; <b>Reflect</b>, tick consent, and submit.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_workspace() -> None:
    # Trigger desktop-to-IDE click transition animation when entering Workspace
    if st.session_state.get("play_desktop_boot"):
        render_desktop_launch_transition()
        st.session_state.play_desktop_boot = False

    summary = current_draft_summary()
    hcol1, hcol2 = st.columns([4.6, 1.1])
    with hcol1:
        render_compact_subpage_header(
            "🛠️ Learning Workspace",
            "Follow the color-coded stages: Code Lab IDE · Think (Blue) · Pair (Cyan) · GenAI (Purple) · Audit (Amber) · Reflect (Green)",
            f"Progress: {summary['completeness_score']} Stages · {summary['missions_completed']}/{len(MISSIONS)} Missions",
        )
    with hcol2:
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        if st.button("🖥️ Replay Boot", help="Replay Desktop → IDE Launch Animation", use_container_width=True):
            st.session_state.play_desktop_boot = True
            st.rerun()

    tab_ide, tab_think, tab_pair, tab_genai, tab_audit, tab_reflect = st.tabs([
        "💻 Code Lab IDE",
        "🔵 1. Think",
        "🩵 2. Pair",
        "🟣 3. GenAI",
        "🟠 4. Audit",
        "🟢 5. Reflect",
    ])

    with tab_ide:
        render_code_lab_ide()

    with tab_think:
        st.markdown(
            """
            <div class='stage-banner-think'>
                <div style='font-weight:800; font-size:1.1rem; color:#93C5FD;'>🔵 Stage 1: Think — Mathematical Reasoning First</div>
                <div class='muted'>Articulate the math invariant in plain English before touching Python syntax. Saving unlocks your <b>Logic Blueprint</b> inside the IDE.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.think_done:
            st.success("✅ Saved & synced to 'Code Lab IDE → Blueprint' and AI Studio.")

        with st.form("think_form"):
            think_math = st.text_area(
                "1) Explain the mathematical logic for simplifying a fraction",
                value=st.session_state.think_math,
                height=120,
                placeholder="Example: To simplify a/b, find gcd(a, b) using repeated remainders...",
            )
            think_python = st.text_area(
                "2) Bridge the idea to Python constructs",
                value=st.session_state.think_python,
                height=110,
                placeholder="Example: Use a while loop with modulo (%) until b == 0...",
            )
            submitted = st.form_submit_button("💾 Save Think Stage & Unlock Blueprint", type="primary", use_container_width=True)

        if submitted:
            st.session_state.think_math = think_math
            st.session_state.think_python = think_python
            st.session_state.think_done = bool(think_math.strip() or think_python.strip())
            st.toast("✅ Think stage saved & synced to IDE!")
            st.rerun()

    with tab_pair:
        st.markdown(
            """
            <div class='stage-banner-pair'>
                <div style='font-weight:800; font-size:1.1rem; color:#67E8F9;'>🩵 Stage 2: Pair — Collaborative Pseudocode & Test Design</div>
                <div class='muted'>Compare logic with your partner and design edge-case tests before coding.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.pair_done:
            st.success("✅ Saved & synced to 'Code Lab IDE → Blueprint'.")

        with st.form("pair_form"):
            pseudocode = st.text_area(
                "Group pseudocode / algorithm sketch",
                value=st.session_state.pair_pseudocode,
                height=135,
                placeholder="1. If b == 0 -> return 'Undefined'\n2. Compute g = gcd(a, b)\n3. Return (a // g, b // g)",
            )
            c1, c2 = st.columns(2)
            with c1:
                roles = st.text_area(
                    "Collaboration roles (e.g., Driver & Navigator — no real names)",
                    value=st.session_state.pair_roles,
                    height=95,
                )
            with c2:
                tests = st.text_area(
                    "Planned edge-case test inputs",
                    value=st.session_state.pair_tests,
                    height=95,
                )
            submitted = st.form_submit_button("💾 Save Pair Stage & Sync Pseudocode", type="primary", use_container_width=True)

        if submitted:
            st.session_state.pair_pseudocode = pseudocode
            st.session_state.pair_roles = roles
            st.session_state.pair_tests = tests
            st.session_state.pair_done = bool(pseudocode.strip() or roles.strip() or tests.strip())
            st.toast("✅ Pair stage saved & synced to IDE!")
            st.rerun()

    with tab_genai:
        st.markdown(
            """
            <div class='stage-banner-genai'>
                <div style='font-weight:800; font-size:1.1rem; color:#D8B4FE;'>🟣 Stage 3: GenAI Support — Strategic AI Consultation Log</div>
                <div class='muted'>Document why you consulted AI Studio, what prompt you used, and whether you accepted its hint. (Or click <b>📝 Log to 3. GenAI</b> inside AI Studio!)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.genai_done:
            st.success("✅ GenAI stage saved.")

        with st.form("genai_form"):
            reason = st.text_area("Why did you consult AI at this point?", value=st.session_state.genai_reason, height=75)
            prompt = st.text_area("Prompt / question asked in AI Studio", value=st.session_state.genai_prompt, height=105)
            output = st.text_area("AI reasoning / suggestion summary", value=st.session_state.genai_output, height=105)
            use_decision = st.text_area("Decision: Did you accept or adapt the suggestion? Why?", value=st.session_state.genai_use, height=95)
            submitted = st.form_submit_button("💾 Save GenAI Stage", type="primary", use_container_width=True)

        if submitted:
            st.session_state.genai_reason = reason
            st.session_state.genai_prompt = prompt
            st.session_state.genai_output = output
            st.session_state.genai_use = use_decision
            st.session_state.genai_done = bool(reason.strip() or prompt.strip() or output.strip() or use_decision.strip())
            st.toast("✅ GenAI stage saved!")
            st.rerun()

    with tab_audit:
        st.markdown(
            """
            <div class='stage-banner-audit'>
                <div style='font-weight:800; font-size:1.1rem; color:#FCD34D;'>🟠 Stage 4: Audit — Critical Verification Checklist</div>
                <div class='muted'>Never trust AI blindly. Audit correctness, return types, boundary cases, and cognitive ownership.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.audit_done:
            st.success("✅ Audit stage saved.")

        with st.form("audit_form"):
            c1, c2 = st.columns(2)
            with c1:
                accuracy = st.checkbox("Verified mathematical & code correctness", value=st.session_state.audit_accuracy)
                clarity = st.checkbox("Verified explanation clarity", value=st.session_state.audit_clarity)
            with c2:
                edge_cases = st.checkbox("Tested hidden & boundary cases (e.g., b == 0)", value=st.session_state.audit_edge_cases)
                overreliance = st.checkbox("Checked that AI did not replace our own reasoning", value=st.session_state.audit_overreliance)

            judgement = st.text_area("Final critical judgement on AI support", value=st.session_state.audit_judgement, height=110)
            submitted = st.form_submit_button("💾 Save Audit Stage", type="primary", use_container_width=True)

        if submitted:
            st.session_state.audit_accuracy = accuracy
            st.session_state.audit_clarity = clarity
            st.session_state.audit_edge_cases = edge_cases
            st.session_state.audit_overreliance = overreliance
            st.session_state.audit_judgement = judgement
            st.session_state.audit_done = bool(accuracy or clarity or edge_cases or overreliance or judgement.strip())
            st.toast("✅ Audit stage saved!")
            st.rerun()

    with tab_reflect:
        st.markdown(
            """
            <div class='stage-banner-reflect'>
                <div style='font-weight:800; font-size:1.1rem; color:#6EE7B7;'>🟢 Stage 5: Reflect — Metacognition & Final Archive</div>
                <div class='muted'>Distinguish where AI accelerated debugging vs. where human mathematical judgement was indispensable.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.reflect_done:
            st.success("✅ Reflect stage saved.")

        with st.form("reflect_form"):
            helpful = st.text_area("What did AI help with?", value=st.session_state.reflect_helpful, height=95)
            human = st.text_area("What still required human judgement?", value=st.session_state.reflect_human, height=95)
            next_time = st.text_area("What would you improve next time?", value=st.session_state.reflect_next, height=95)
            submitted = st.form_submit_button("💾 Save Reflect Stage", type="primary", use_container_width=True)

        if submitted:
            st.session_state.reflect_helpful = helpful
            st.session_state.reflect_human = human
            st.session_state.reflect_next = next_time
            st.session_state.reflect_done = bool(helpful.strip() or human.strip() or next_time.strip())
            st.toast("✅ Reflect stage saved!")
            st.rerun()

        st.markdown("---")
        id_valid, _ = is_valid_anonymous_id(st.session_state.group_id)
        if not st.session_state.consent_agreed:
            st.warning("Tick the voluntary consent checkbox in the left sidebar before submitting.")

        if st.button(
            "💾 Submit Final Session Archive",
            type="primary",
            use_container_width=True,
            disabled=not (st.session_state.consent_agreed and id_valid),
        ):
            record = build_submission_record()
            append_submission(record)
            st.session_state.last_submission_message = f"Submission saved at {record['timestamp']}."
            st.toast(f"✅ {st.session_state.last_submission_message}")


def render_code_lab_ide() -> None:
    mission = get_mission_by_id(st.session_state.selected_mission)
    feedback = st.session_state.mission_feedback.get(mission["id"])
    current_code = st.session_state.code_buffers[mission["id"]]

    # Realistic Computer Monitor Screen Container wrapping the entire 3-Zone IDE
    monitor_screen = st.container()
    with monitor_screen:
        st.markdown(
            f"<div class='monitor-anchor'></div>"
            f"<div class='monitor-os-bar'>"
            f"<div class='mac-dots'>"
            f"<span class='mac-dot mac-red'></span>"
            f"<span class='mac-dot mac-yellow'></span>"
            f"<span class='mac-dot mac-green'></span>"
            f"</div>"
            f"<div class='os-window-title'>🐍 LogicBridge IDE — ~/workspace/missions/{mission['id']}.py</div>"
            f"<div class='os-status-pills'><span>PyCharm / VS Code Mode</span><span>·</span><span>Python 3.12</span></div>"
            f"</div>",
            unsafe_allow_html=True,
        )

        left, middle, right = st.columns([1.05, 1.75, 1.2], gap="medium")

        # ZONE 1 (LEFT): MISSION EXPLORER & BLUEPRINT (BLUE ACCENT)
        with left:
            st.markdown("<div class='zone-header-blue'>📁 ZONE 1 · MISSIONS &amp; BLUEPRINT</div>", unsafe_allow_html=True)
            with st.container(height=610):
                l_tab1, l_tab2 = st.tabs(["📁 Missions", "🧭 Blueprint"])

                with l_tab1:
                    for m in MISSIONS:
                        done = "✅" if m["id"] in st.session_state.completed_missions else "⬜"
                        is_current = m["id"] == mission["id"]
                        if st.button(
                            f"{done} {m['title']}",
                            use_container_width=True,
                            key=f"explorer_{m['id']}",
                            type="primary" if is_current else "secondary",
                        ):
                            st.session_state.selected_mission = m["id"]
                            st.session_state.editing_msg_index = None
                            st.rerun()

                    st.markdown(
                        f"""
                        <div class='panel-box' style='margin-top: 12px; border-left: 4px solid #3B82F6;'>
                            <b>🎯 Current Goal</b><br>
                            <span class='muted'>{mission["goal"]}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    st.markdown("**👀 Public Test Cases**")
                    for t in mission["public_tests"]:
                        st.markdown(
                            f"""
                            <div class='explorer-item'>
                                <b>In:</b> <code>{t["input"]}</code> &nbsp;→&nbsp;
                                <b>Expected:</b> <code>{t["expected"]}</code>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                with l_tab2:
                    if (
                        st.session_state.think_math.strip()
                        or st.session_state.think_python.strip()
                        or st.session_state.pair_pseudocode.strip()
                    ):
                        st.markdown("**🧭 Unlocked Logic Blueprint**")
                        if st.session_state.think_math.strip():
                            st.caption("**Math Logic:**")
                            st.write(st.session_state.think_math)
                        if st.session_state.think_python.strip():
                            st.caption("**Python Bridge:**")
                            st.write(st.session_state.think_python)
                        if st.session_state.pair_pseudocode.strip():
                            st.caption("**Pseudocode:**")
                            st.code(st.session_state.pair_pseudocode, language="text")
                    else:
                        st.info("🔒 Save notes in **🔵 1. Think** or **🩵 2. Pair** to unlock your synced Blueprint here.")

                    code_edited = current_code.strip() != mission["starter_code"].strip()
                    mission_passed = mission["id"] in st.session_state.completed_missions

                    st.markdown("**🪜 Stage Checklist**")
                    steps = [
                        ("Save math idea (Think)", st.session_state.think_done),
                        ("Save pseudocode (Pair)", st.session_state.pair_done),
                        ("Write & run code", code_edited or mission_passed),
                        ("Pass all tests", mission_passed),
                        ("Save Audit & Reflect", st.session_state.audit_done or st.session_state.reflect_done),
                    ]
                    for label, done in steps:
                        st.markdown(
                            f"<div class='step-box'>{'✅' if done else '⬜'} {label}</div>",
                            unsafe_allow_html=True,
                        )

        # ZONE 2 (MIDDLE): PYTHON SANDBOX & TEST CONSOLE (EMERALD ACCENT)
        with middle:
            st.markdown("<div class='zone-header-slate'>💻 ZONE 2 · PYTHON SANDBOX &amp; TEST CONSOLE</div>", unsafe_allow_html=True)
            code = ace_editor(
                "Python Workspace",
                current_code,
                key=f"editor_{mission['id']}",
                height=320,
            )
            st.session_state.code_buffers[mission["id"]] = code

            b1, b2, b3, b4 = st.columns(4)
            with b1:
                if st.button("▶ Run Code", type="primary", use_container_width=True, key=f"run_{mission['id']}"):
                    st.session_state.run_counts[mission["id"]] = st.session_state.run_counts.get(mission["id"], 0) + 1
                    result = grade_code(code, mission)
                    st.session_state.mission_feedback[mission["id"]] = result
                    st.session_state.last_checked_mission = mission["id"]
                    if result["ok"]:
                        unlock_for_mission(mission)
                        st.toast("🏆 Mission passed! New Knowledge Map tutorials unlocked!")
                    st.rerun()

            with b2:
                if st.button("💡 Hint", use_container_width=True, key=f"hint_{mission['id']}"):
                    current = st.session_state.hint_levels.get(mission["id"], 0)
                    max_hints = len(mission["hints"])
                    if current < max_hints:
                        st.session_state.hint_levels[mission["id"]] = current + 1
                        st.toast(f"💡 Unlocked Hint {current + 1}/{max_hints} below!")
                    else:
                        st.toast(f"💡 All {max_hints} hints are already shown below.")
                    st.rerun()

            with b3:
                if st.button("📋 Tests", use_container_width=True, key=f"tests_{mission['id']}"):
                    st.session_state.last_checked_mission = mission["id"]
                    st.session_state.mission_feedback.setdefault(
                        mission["id"],
                        {
                            "ok": False,
                            "type": "info",
                            "diag_tag": "",
                            "level": "partial",
                            "message": "Visible tests shown below. Write or refine your code, then click Run.",
                            "passed": 0,
                            "total": len(mission["public_tests"]) + len(mission["hidden_tests"]),
                            "details": [
                                {
                                    "input": t["input"],
                                    "expected": t["expected"],
                                    "result": "Not run yet",
                                    "ok": False,
                                    "public": True,
                                }
                                for t in mission["public_tests"]
                            ],
                        },
                    )
                    st.rerun()

            with b4:
                if st.button("↺ Reset", use_container_width=True, key=f"reset_{mission['id']}"):
                    st.session_state.code_buffers[mission["id"]] = mission["starter_code"]
                    st.session_state.hint_levels[mission["id"]] = 0
                    st.session_state.mission_feedback.pop(mission["id"], None)
                    st.rerun()

            st.markdown("#### ✅ Output Console")
            render_feedback_panel(feedback, mission)

        # ZONE 3 (RIGHT): AI REASONING STUDIO & KNOWLEDGE BADGES (PURPLE ACCENT)
        with right:
            st.markdown("<div class='zone-header-purple'>✨ ZONE 3 · AI STUDIO &amp; KNOWLEDGE BADGES</div>", unsafe_allow_html=True)
            with st.container(height=610):
                active_thread = get_or_create_active_thread(mission["id"])
                engine_label = get_active_engine_label()

                st.markdown(
                    f"""
                    <div class='studio-banner'>
                        <div style='font-weight:800; font-size:1.02rem; margin-bottom:4px;'>✨ Logic Bridge AI Studio</div>
                        <div style='font-size:0.78rem; color:#EDE9FE; margin-bottom:6px;'>⚙️ {engine_label}</div>
                        <div style='font-size:0.79rem; color:#DDD6FE;'>
                            • Dedicated wide-screen pop-up reasoning window<br>
                            • Visible Chain-of-Thought &amp; live streaming<br>
                            • Saved threads, edit prompts &amp; regenerate
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if st.button(
                    "✨ Open AI Studio Window",
                    type="primary",
                    use_container_width=True,
                    key=f"launch_studio_btn_{mission['id']}",
                ):
                    st.session_state.ai_studio_open = True
                    st.session_state.ai_studio_mission_id = mission["id"]
                    st.rerun()

                msg_count = len(active_thread["messages"])
                with st.container(border=True):
                    st.markdown(f"**💬 Active Thread:** `{active_thread['title']}`")
                    st.caption(f"{msg_count} messages · Updated: {active_thread.get('updated_at', '')}")
                    if msg_count > 0:
                        last_m = active_thread["messages"][-1]
                        preview = last_m["content"].replace("\n", " ")[:135]
                        if len(last_m["content"]) > 135:
                            preview += "..."
                        st.markdown(f"<span class='muted'><b>Latest:</b> {preview}</span>", unsafe_allow_html=True)
                        if st.button("↗ Continue in AI Studio", use_container_width=True, key=f"resume_btn_{mission['id']}"):
                            st.session_state.ai_studio_open = True
                            st.session_state.ai_studio_mission_id = mission["id"]
                            st.rerun()

                with st.expander("📚 Concept Scaffolds (Unlocks)", expanded=True):
                    for key in mission["unlocks"]:
                        unlocked = key in st.session_state.unlocked_knowledge
                        item = KNOWLEDGE_LIBRARY[key]
                        cls = "assistant-card-green" if unlocked else "assistant-card"
                        badge = "🏆 Mastered" if unlocked else "📖 Scaffold"
                        pro_tip_html = f"<br><br><b>💡 Pro Tip:</b> {item['pro_tip']}" if unlocked else ""
                        st.markdown(
                            f"""
                            <div class='{cls}'>
                                <b>{item["title"]}</b> <span class='mini-tag'>{badge}</span><br>
                                <span class='muted'>{item["body"]}{pro_tip_html}</span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        st.code(item["example"], language="python")

                with st.expander("🧩 Common Mistakes", expanded=False):
                    for m in mission["common_mistakes"]:
                        st.write(f"- {m}")

                with st.expander("🌐 Full Knowledge Map", expanded=False):
                    unlocked_set = set(st.session_state.unlocked_knowledge)
                    for key, item in KNOWLEDGE_LIBRARY.items():
                        if key in unlocked_set:
                            st.markdown(f"**{item['title']}** 🏆 *(Unlocked)*")
                            st.caption(f"💡 {item['pro_tip']}")
                        else:
                            req_mission = get_unlock_source_label(key)
                            st.markdown(f"**{item['title']}** 🔒 *(Pass {req_mission})*")

    # Metallic Monitor Stand & Base directly below the Monitor Bezel
    st.markdown(
        "<div class='monitor-hardware-chin'>LOGIC BRIDGE DISPLAY · 27-INCH STUDIO SANDBOX</div>"
        "<div class='monitor-stand-neck'></div>"
        "<div class='monitor-stand-base'></div>",
        unsafe_allow_html=True,
    )


def render_teacher_live_checker() -> None:
    st.subheader("Teacher Live Checker")
    st.caption("Paste student code during class to demonstrate edge-case grading.")

    mission_id = st.selectbox(
        "Choose a checking target",
        options=[m["id"] for m in MISSIONS],
        format_func=lambda x: get_mission_by_id(x)["title"],
        index=[m["id"] for m in MISSIONS].index(st.session_state.teacher_checker_mission),
        key="teacher_checker_select",
    )
    st.session_state.teacher_checker_mission = mission_id
    mission = get_mission_by_id(mission_id)

    default_demo = st.session_state.teacher_live_code or mission["starter_code"]
    teacher_code = ace_editor(
        "Paste demonstration code here",
        default_demo,
        key="teacher_live_editor",
        height=280,
    )
    st.session_state.teacher_live_code = teacher_code

    c1, c2 = st.columns(2)
    with c1:
        if st.button("▶ Check Demo Code", type="primary", use_container_width=True, key="teacher_check_btn"):
            st.session_state.teacher_live_feedback = grade_code(teacher_code, mission)
    with c2:
        if st.button("↺ Load Starter Code", use_container_width=True, key="teacher_load_starter"):
            st.session_state.teacher_live_code = mission["starter_code"]
            st.rerun()

    if st.session_state.teacher_live_feedback:
        render_feedback_panel(st.session_state.teacher_live_feedback, mission)


def render_teacher_dashboard() -> None:
    render_compact_subpage_header(
        "📊 Instructor Analytics & Evaluation Dashboard",
        "Visual learning telemetry, stage completion distribution, live code demo checker, and anonymized exports.",
        "Instructor Access",
    )

    if not st.session_state.teacher_authenticated:
        st.info("🔒 Enter the instructor passcode to view aggregated submissions.")
        with st.form("teacher_login_form"):
            pwd = st.text_input("Instructor Passcode", type="password", placeholder="Enter passcode")
            login_btn = st.form_submit_button("Unlock Dashboard", type="primary")
        if login_btn:
            if pwd == TEACHER_PASSCODE:
                st.session_state.teacher_authenticated = True
                st.rerun()
            else:
                st.error("Incorrect passcode.")
        return

    top_col1, top_col2 = st.columns([4, 1])
    with top_col2:
        if st.button("🔒 Lock Dashboard", use_container_width=True):
            st.session_state.teacher_authenticated = False
            st.rerun()

    records = load_submissions()
    summary_df = summary_dataframe(records)

    total_subs = len(records)
    avg_missions = round(summary_df["Missions"].mean(), 1) if total_subs > 0 else 0.0
    avg_ai_chats = round(summary_df["AI Chats"].mean(), 1) if total_subs > 0 else 0.0
    avg_runs = round(summary_df["Runs"].mean(), 1) if total_subs > 0 else 0.0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Anonymous Submissions", total_subs)
    m2.metric("Avg Missions Passed", f"{avg_missions} / {len(MISSIONS)}")
    m3.metric("Avg AI Studio Turns", avg_ai_chats)
    m4.metric("Avg Sandbox Runs", avg_runs)

    st.markdown("---")
    tab1, tab2, tab3 = st.tabs(["📈 Visual Analytics & Logs", "💻 Live Checker", "⬇️ Exports & Retention"])

    with tab1:
        if not summary_df.empty:
            ch1, ch2 = st.columns(2, gap="large")
            with ch1:
                st.markdown("**Stage Completion Breakdown (Number of Submissions)**")
                stage_counts = pd.DataFrame(
                    {
                        "Stage": ["1. Think", "2. Pair", "3. GenAI", "4. Audit", "5. Reflect"],
                        "Completed": [
                            sum(1 for r in records if r.get("think_done")),
                            sum(1 for r in records if r.get("pair_done")),
                            sum(1 for r in records if r.get("genai_done")),
                            sum(1 for r in records if r.get("audit_done")),
                            sum(1 for r in records if r.get("reflect_done")),
                        ],
                    }
                ).set_index("Stage")
                st.bar_chart(stage_counts, color="#5C7CFA")

            with ch2:
                st.markdown("**Overall Progress Score Distribution**")
                chart_data = summary_df["Progress"].value_counts().sort_index()
                st.bar_chart(chart_data, color="#10B981")

            st.markdown("**Submitted Session Records**")
            st.dataframe(summary_df, use_container_width=True, hide_index=True)
        else:
            st.info("No anonymous submissions recorded yet.")

    with tab2:
        render_teacher_live_checker()

    with tab3:
        st.subheader("Download Anonymized Evidence")
        csv_data = summary_df.to_csv(index=False).encode("utf-8")
        json_data = json.dumps(records, ensure_ascii=False, indent=2, default=str).encode("utf-8")

        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                "⬇️ Download Submission Summary (CSV)",
                data=csv_data,
                file_name="submission_summary.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with c2:
            st.download_button(
                "⬇️ Download Full Evidence Archive (JSON)",
                data=json_data,
                file_name="evidence_archive.json",
                mime="application/json",
                use_container_width=True,
            )

        st.markdown("---")
        st.subheader("Data Retention & Compliance Controls")
        st.session_state.confirm_purge = st.checkbox(
            "I have backed up the data and want to permanently delete all stored records.",
            value=st.session_state.confirm_purge,
        )
        if st.button(
            "🗑️ Delete All Stored Records",
            disabled=not st.session_state.confirm_purge,
        ):
            clear_all_submissions()
            st.session_state.confirm_purge = False
            st.success("All stored submission records have been permanently deleted.")
            st.rerun()


# =========================================================
# MAIN
# =========================================================
def main() -> None:
    init_session()
    render_sidebar()

    page = st.session_state.page

    if page == "1. Home":
        render_home()
    elif page == "2. Learning Workspace":
        render_workspace()
    elif page == "3. Teacher Dashboard":
        render_teacher_dashboard()
    else:
        render_home()

    if st.session_state.get("ai_studio_open"):
        open_ai_studio_dialog(st.session_state.get("ai_studio_mission_id", st.session_state.selected_mission))


if __name__ == "__main__":
    main()
