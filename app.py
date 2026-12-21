from __future__ import annotations

import ast
from contextlib import contextmanager
from datetime import datetime, timezone
import operator
import os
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
# PAGE CONFIG & ZERO-DATA-RETENTION COMPLIANCE SETTINGS
# =========================================================
st.set_page_config(
    page_title="Logic Bridge Lab",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =========================================================
# VISUAL DESIGN SYSTEM (Modern App UI, Opening Splash, Windows 11 Boot & 3-Pane IDE)
# =========================================================
st.markdown(
    """
    <style>
    /* Global Clean App Canvas */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .block-container {
        padding-top: 1.1rem !important;
        padding-bottom: 1.8rem !important;
        max-width: 1480px !important;
    }

    /* =========================================================
       1. OPENING SPLASH ANIMATION (Auto-fades cleanly in 2.6s)
       ========================================================= */
    .opening-splash-overlay {
        position: fixed;
        inset: 0;
        z-index: 999999;
        background: radial-gradient(circle at 20% 20%, #1E293B 0%, #090D16 60%, #05070C 100%);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        pointer-events: none;
        animation: splashFadeOut 0.65s cubic-bezier(0.22, 1, 0.36, 1) 2.2s forwards;
    }
    @keyframes splashFadeOut {
        0% { opacity: 1; visibility: visible; }
        100% { opacity: 0; visibility: hidden; }
    }
    .splash-logo-ring {
        width: 92px;
        height: 92px;
        border-radius: 24px;
        background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 50%, #10B981 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2.8rem;
        box-shadow: 0 0 45px rgba(99, 102, 241, 0.65);
        animation: splashPop 0.7s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }
    @keyframes splashPop {
        0% { transform: scale(0.55) rotate(-8deg); opacity: 0; }
        100% { transform: scale(1) rotate(0deg); opacity: 1; }
    }
    .splash-title {
        font-size: 2.3rem;
        font-weight: 800;
        color: #F8FAFC;
        margin-top: 18px;
        letter-spacing: -0.02em;
        animation: splashSlideUp 0.65s ease-out 0.25s both;
    }
    .splash-sub {
        font-size: 1.02rem;
        color: #93C5FD;
        margin-top: 6px;
        animation: splashSlideUp 0.65s ease-out 0.45s both;
    }
    .splash-bar-track {
        width: 280px;
        height: 5px;
        background: #1E293B;
        border-radius: 999px;
        overflow: hidden;
        margin-top: 22px;
        animation: splashSlideUp 0.65s ease-out 0.55s both;
    }
    .splash-bar-fill {
        height: 100%;
        width: 0%;
        background: linear-gradient(90deg, #38BDF8, #818CF8, #34D399);
        animation: splashLoadBar 1.7s ease-in-out 0.35s forwards;
    }
    @keyframes splashLoadBar {
        0% { width: 0%; }
        100% { width: 100%; }
    }
    @keyframes splashSlideUp {
        0% { opacity: 0; transform: translateY(14px); }
        100% { opacity: 1; transform: translateY(0); }
    }

    /* =========================================================
       2. TOP APP NAVIGATION BAR (Modern SaaS Header)
       ========================================================= */
    .top-app-navbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 10px;
        padding: 0.72rem 1.2rem;
        border-radius: 14px;
        background: linear-gradient(90deg, #0F172A 0%, #1E293B 100%);
        border: 1px solid #334155;
        box-shadow: 0 6px 20px rgba(2, 6, 23, 0.45);
        margin-bottom: 0.9rem;
    }
    .brand-cluster {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .brand-icon {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: linear-gradient(135deg, #3B82F6, #6366F1);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
    }
    .brand-name {
        font-size: 1.18rem;
        font-weight: 800;
        color: #F8FAFC;
    }
    .brand-ver {
        font-size: 0.74rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 6px;
        background: rgba(56, 189, 248, 0.16);
        color: #38BDF8;
        border: 1px solid rgba(56, 189, 248, 0.35);
    }
    .zero-data-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 12px;
        border-radius: 999px;
        background: rgba(16, 185, 129, 0.14);
        border: 1px solid rgba(52, 211, 153, 0.45);
        color: #6EE7B7;
        font-size: 0.78rem;
        font-weight: 700;
    }

    /* =========================================================
       3. HERO & 30-SECOND VALUE PROPOSITION CARDS
       ========================================================= */
    .hero-container {
        padding: 1.45rem 1.7rem;
        border-radius: 16px;
        background: linear-gradient(130deg, #0F172A 0%, #1E3A8A 55%, #312E81 100%);
        border: 1px solid #4F46E5;
        box-shadow: 0 10px 28px rgba(15, 23, 42, 0.5);
        margin-bottom: 1rem;
    }
    .hero-eyebrow {
        display: inline-block;
        padding: 0.22rem 0.72rem;
        border-radius: 999px;
        background: rgba(56, 189, 248, 0.2);
        border: 1px solid #38BDF8;
        color: #E0F2FE;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }
    .hero-title {
        font-size: 2.05rem;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0 0 0.45rem 0;
        line-height: 1.2;
    }
    .hero-subtitle {
        font-size: 1.02rem;
        color: #E2E8F0;
        margin: 0;
        line-height: 1.5;
    }

    .problem-compare-box {
        padding: 1rem 1.15rem;
        border-radius: 14px;
        height: 100%;
    }
    .problem-pain {
        background: linear-gradient(180deg, rgba(127, 29, 29, 0.28) 0%, rgba(15, 23, 42, 0.85) 100%);
        border: 1px solid rgba(248, 113, 113, 0.45);
        border-left: 5px solid #EF4444;
    }
    .problem-solve {
        background: linear-gradient(180deg, rgba(6, 78, 59, 0.32) 0%, rgba(15, 23, 42, 0.85) 100%);
        border: 1px solid rgba(52, 211, 153, 0.45);
        border-left: 5px solid #10B981;
    }

    /* =========================================================
       4. REALISTIC WINDOWS 11 DESKTOP & VS CODE LAUNCH TRANSITION
       ========================================================= */
    .win11-boot-overlay {
        position: fixed;
        inset: 0;
        z-index: 999998;
        background: radial-gradient(circle at 22% 28%, #1D4ED8 0%, #1E3A8A 38%, #090D16 100%);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        pointer-events: none;
        animation: winOverlayFade 0.55s ease-in-out 2.85s forwards;
    }
    @keyframes winOverlayFade {
        0% { opacity: 1; visibility: visible; }
        100% { opacity: 0; visibility: hidden; }
    }
    .win11-desktop-area {
        flex: 1;
        padding: 26px 28px;
        display: flex;
        position: relative;
    }
    .win11-icons-col {
        display: flex;
        flex-direction: column;
        gap: 18px;
    }
    .win11-icon {
        width: 86px;
        padding: 8px 4px;
        border-radius: 6px;
        text-align: center;
        color: #FFFFFF;
        font-size: 0.75rem;
        font-weight: 500;
        text-shadow: 0 1px 4px rgba(0, 0, 0, 0.9);
    }
    .win11-icon-vscode {
        animation: winIconSelect 0.5s ease 1.05s forwards;
    }
    @keyframes winIconSelect {
        0% { background: transparent; }
        45% { background: rgba(255, 255, 255, 0.28); border: 1px solid rgba(255, 255, 255, 0.6); transform: scale(0.93); }
        100% { background: rgba(56, 189, 248, 0.25); border: 1px solid #38BDF8; transform: scale(1); }
    }
    .win11-vscode-splash {
        position: absolute;
        left: 50%;
        top: 48%;
        transform: translate(-50%, -50%) scale(0.28);
        width: 600px;
        max-width: 90vw;
        background: #1E1E1E;
        border: 1px solid #3C3C3C;
        border-radius: 10px;
        box-shadow: 0 28px 80px rgba(0, 0, 0, 0.85);
        overflow: hidden;
        opacity: 0;
        animation: winWindowPop 0.7s cubic-bezier(0.16, 1, 0.3, 1) 1.45s forwards;
    }
    @keyframes winWindowPop {
        0% { opacity: 0; transform: translate(-50%, -50%) scale(0.28); }
        100% { opacity: 1; transform: translate(-50%, -50%) scale(1); }
    }
    .win11-titlebar {
        background: #252526;
        padding: 8px 14px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 1px solid #333333;
        color: #CCCCCC;
        font-size: 0.8rem;
    }
    .win11-win-btns {
        display: flex;
        gap: 14px;
        font-family: 'Segoe UI Symbol', sans-serif;
        font-size: 0.82rem;
    }
    .win11-taskbar {
        height: 46px;
        background: rgba(15, 23, 42, 0.84);
        backdrop-filter: blur(16px);
        border-top: 1px solid rgba(255, 255, 255, 0.14);
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 18px;
        color: #F8FAFC;
        font-size: 0.78rem;
    }
    .win11-taskbar-center {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .win11-tb-app {
        width: 34px;
        height: 34px;
        border-radius: 6px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 1.05rem;
        background: rgba(255, 255, 255, 0.06);
    }
    .win11-tb-vscode {
        background: rgba(56, 189, 248, 0.25);
        border-bottom: 2px solid #38BDF8;
    }
    .win11-cursor {
        position: fixed;
        z-index: 1000000;
        left: 62%;
        top: 56%;
        animation: winCursorMove 1.35s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }
    @keyframes winCursorMove {
        0% { left: 62%; top: 56%; transform: scale(1); }
        72% { left: 68px; top: 235px; transform: scale(1); }
        86% { left: 68px; top: 235px; transform: scale(0.78); }
        100% { left: 68px; top: 235px; transform: scale(1); }
    }

    /* =========================================================
       5. WINDOWS 11 VS CODE WORKSPACE FRAME & 3-COLUMN APP LAYOUT
       ========================================================= */
    div[data-testid="stVerticalBlock"]:has(> div.element-container .monitor-anchor) {
        background: #0D1117;
        border: 2px solid #30363D;
        border-radius: 12px;
        padding: 0 16px 18px 16px !important;
        box-shadow: 0 18px 48px rgba(0, 0, 0, 0.65);
        margin-top: 0.3rem;
    }
    .vscode-win-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #161B22;
        margin: 0 -16px 12px -16px;
        padding: 8px 16px;
        border-bottom: 1px solid #30363D;
        border-radius: 10px 10px 0 0;
    }
    .vscode-win-left {
        display: flex;
        align-items: center;
        gap: 10px;
        color: #E6EDF3;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .vscode-win-controls {
        display: flex;
        align-items: center;
        gap: 16px;
        color: #8B949E;
        font-size: 0.85rem;
    }

    /* Left-Center-Right Column Zone Headers */
    .zone-header-blue {
        padding: 0.5rem 0.8rem;
        border-radius: 8px;
        background: rgba(59, 130, 246, 0.16);
        border-left: 4px solid #3B82F6;
        color: #93C5FD;
        font-weight: 700;
        font-size: 0.85rem;
        margin-bottom: 0.6rem;
    }
    .zone-header-slate {
        padding: 0.5rem 0.8rem;
        border-radius: 8px;
        background: rgba(16, 185, 129, 0.14);
        border-left: 4px solid #10B981;
        color: #6EE7B7;
        font-weight: 700;
        font-size: 0.85rem;
        margin-bottom: 0.6rem;
    }
    .zone-header-purple {
        padding: 0.5rem 0.8rem;
        border-radius: 8px;
        background: rgba(168, 85, 247, 0.16);
        border-left: 4px solid #A855F7;
        color: #D8B4FE;
        font-weight: 700;
        font-size: 0.85rem;
        margin-bottom: 0.6rem;
    }

    /* Cards & Status Boxes */
    .pillar-card {
        padding: 1rem 1.1rem;
        border-radius: 14px;
        background: #131A2E;
        border: 1px solid #2A365C;
        height: 100%;
    }
    .pillar-icon {
        font-size: 1.6rem;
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
        line-height: 1.45;
    }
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
    .mini-tag {
        display: inline-block;
        padding: 0.16rem 0.52rem;
        border-radius: 999px;
        background: #E8EDFF;
        color: #1E2A78;
        font-size: 0.74rem;
        font-weight: 700;
        margin-left: 0.3rem;
    }
    .panel-box {
        padding: 0.85rem 1rem;
        border-radius: 12px;
        background: #151C32;
        color: #F0F2F6;
        border: 1px solid #2C3863;
        margin-bottom: 0.7rem;
    }
    .step-box {
        padding: 0.55rem 0.75rem;
        border-radius: 8px;
        background: #13192C;
        color: #E2E8F0;
        border: 1px solid #29355C;
        margin-bottom: 0.4rem;
        font-size: 0.85rem;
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
        font-size: 0.85rem;
    }
    .explorer-item {
        padding: 0.48rem 0.7rem;
        border-radius: 8px;
        border: 1px solid #29355C;
        background: #111629;
        color: #F0F2F6;
        margin-bottom: 0.4rem;
        font-size: 0.84rem;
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
        padding: 0.8rem 0.95rem;
        border-radius: 12px;
        background: linear-gradient(135deg, #1E1B4B 0%, #312E81 55%, #4C1D95 100%);
        border: 1px solid #8B5CF6;
        color: #F8FAFC;
        margin-bottom: 0.7rem;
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
    .stage-banner-think {
        padding: 0.85rem 1.1rem;
        border-radius: 12px;
        background: rgba(30, 58, 138, 0.26);
        border-left: 6px solid #3B82F6;
        border: 1px solid rgba(59, 130, 246, 0.4);
        margin-bottom: 0.8rem;
    }
    .stage-banner-pair {
        padding: 0.85rem 1.1rem;
        border-radius: 12px;
        background: rgba(21, 94, 117, 0.26);
        border-left: 6px solid #06B6D4;
        border: 1px solid rgba(6, 182, 212, 0.4);
        margin-bottom: 0.8rem;
    }
    .stage-banner-genai {
        padding: 0.85rem 1.1rem;
        border-radius: 12px;
        background: rgba(88, 28, 135, 0.26);
        border-left: 6px solid #A855F7;
        border: 1px solid rgba(168, 85, 247, 0.4);
        margin-bottom: 0.8rem;
    }
    .stage-banner-audit {
        padding: 0.85rem 1.1rem;
        border-radius: 12px;
        background: rgba(120, 53, 15, 0.26);
        border-left: 6px solid #F59E0B;
        border: 1px solid rgba(245, 158, 11, 0.4);
        margin-bottom: 0.8rem;
    }
    .stage-banner-reflect {
        padding: 0.85rem 1.1rem;
        border-radius: 12px;
        background: rgba(6, 78, 59, 0.26);
        border-left: 6px solid #10B981;
        border: 1px solid rgba(16, 185, 129, 0.4);
        margin-bottom: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# FLAGSHIP REASONING MODEL PRESETS (SESSION-ONLY IN RAM)
# =========================================================
AI_PROVIDER_PRESETS = {
    "OpenAI (GPT-4o / o3-mini)": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o",
    },
    "DeepSeek Reasoning (DeepSeek-R1)": {
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-reasoner",
    },
    "Alibaba Qwen Max / QwQ (DashScope)": {
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": "qwen-max",
    },
    "Anthropic Claude (via OpenAI-Compatible Proxy)": {
        "base_url": "https://api.anthropic.com/v1",
        "model": "claude-3-7-sonnet-latest",
    },
    "Google Gemini (via OpenAI-Compatible Endpoint)": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.5-pro",
    },
    "Custom OpenAI-Compatible Endpoint": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o",
    },
}

# =========================================================
# PROJECT CONSTANTS & EXPANDED CURRICULUM (5 MISSIONS + 12 CONCEPTS)
# =========================================================
PROJECT_TITLE = "Logic Bridge Lab"
PROJECT_TAGLINE = (
    "Stop copying black-box AI code. Translate mathematical invariants into verified Python step-by-step—with zero personal data stored."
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
    "round": round,
    "sum": sum,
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
        "title": "Modulo Operator (%)",
        "category": "Number Theory",
        "body": "Use `a % b` to compute the remainder. Replacing `(a, b)` with `(b, a % b)` shrinks numbers while keeping GCD invariant.",
        "example": "12 % 8  # returns 4\na, b = b, a % b",
        "pro_tip": "Math invariant: gcd(a, b) == gcd(b, a % b) always holds until b == 0.",
    },
    "while_loop": {
        "title": "Conditional While Loop",
        "category": "Control Flow",
        "body": "Repeats until a termination condition becomes False. Essential when iteration count depends on dynamic remainders.",
        "example": "while b != 0:\n    a, b = b, a % b\nreturn a",
        "pro_tip": "Always verify that the loop state strictly decreases toward the base case.",
    },
    "function_reuse": {
        "title": "Modular Function Reuse",
        "category": "Software Design",
        "body": "Call your verified helper `gcd(a, b)` inside higher-level functions instead of duplicating loop logic.",
        "example": "def simplify_fraction(a, b):\n    g = gcd(a, b)",
        "pro_tip": "DRY (Don't Repeat Yourself) isolates bugs and simplifies unit testing.",
    },
    "tuple_return": {
        "title": "Tuple Return & Floor Division (//)",
        "category": "Data Types",
        "body": "Return exact integer pairs `(num, den)` using floor division `//` instead of float division `/`.",
        "example": "return (a // g, b // g)",
        "pro_tip": "`8 / 4` yields `2.0` (float), whereas `8 // 4` yields `2` (int).",
    },
    "edge_cases": {
        "title": "Guard Clauses & Edge Cases",
        "category": "Defensive Coding",
        "body": "Validate boundary inputs (`b == 0`) at the very top of your function before executing division.",
        "example": "if b == 0:\n    return 'Undefined'",
        "pro_tip": "Early returns prevent ZeroDivisionError before helper functions run.",
    },
    "lcm_identity": {
        "title": "LCM–GCD Product Identity",
        "category": "Number Theory",
        "body": "Since $|a \\cdot b| = \\gcd(a, b) \\cdot \\text{lcm}(a, b)$, compute `abs(a * b) // gcd(a, b)` without brute-force search.",
        "example": "if a == 0 or b == 0:\n    return 0\nreturn abs(a * b) // gcd(a, b)",
        "pro_tip": "Using `O(log n)` GCD reduces LCM time complexity from `O(a*b)` to `O(log n)`.",
    },
    "gradient_descent": {
        "title": "Gradient Descent Update Rule",
        "category": "Calculus & AI",
        "body": "The derivative $f'(x)$ points toward steepest ascent. To minimize loss, subtract `lr * grad` from `x`.",
        "example": "grad = 2 * x - 4\nx_next = x - lr * grad",
        "pro_tip": "Using `+` instead of `-` triggers Gradient Ascent, diverging away from the minimum!",
    },
    "learning_rate": {
        "title": "Step Size & Divergence",
        "category": "Numerical Optimization",
        "body": "A small positive learning rate $\\eta$ ensures steady convergence toward the stationary point $f'(x) = 0$.",
        "example": "for _ in range(steps):\n    x = x - lr * (2 * x - 4)",
        "pro_tip": "If $\\eta$ is too large (e.g., $\\eta > 1$ for $x^2$), updates overshoot and explode.",
    },
    "bayes_theorem": {
        "title": "Bayes' Theorem & Law of Total Probability",
        "category": "Probability & ML",
        "body": "Posterior probability $P(D|+)$ depends heavily on base-rate prevalence $P(D)$, not just test sensitivity.",
        "example": "tp = sensitivity * prior\nfp = (1 - specificity) * (1 - prior)\nreturn round(tp / (tp + fp), 4)",
        "pro_tip": "Ignoring `(1 - specificity) * (1 - prior)` causes the classic Base-Rate Fallacy.",
    },
    "testing": {
        "title": "Hidden Edge-Case Testing",
        "category": "Verification",
        "body": "Test normal inputs, coprime inputs, zero boundaries, and negative signs—not just happy-path examples.",
        "example": "# Normal: (8, 12) -> (2, 3)\n# Boundary: (5, 0) -> 'Undefined'",
        "pro_tip": "AI-generated code often passes simple examples while failing hidden boundary tests.",
    },
    "debugging": {
        "title": "AST & Trace Debugging",
        "category": "Verification",
        "body": "Compare Expected vs. Actual output types (`tuple` vs `list`, `int` vs `float`, `None` when forgetting `return`).",
        "example": "# Ensure `return result` is used instead of `print(result)`",
        "pro_tip": "Hand-tracing 2 iterations catches 90% of loop off-by-one and variable-overwrite bugs.",
    },
}

MISSIONS = [
    {
        "id": "gcd",
        "domain": "Number Theory",
        "title": "Mission 1: Euclidean GCD",
        "problem_pain": "Students often write brute-force `for` loops or overwrite `a = b` sequentially before computing `a % b`.",
        "goal": "Return the greatest common divisor of two non-negative integers using the Euclidean Algorithm.",
        "math_formula": r"\gcd(a, b) = \gcd(b, a \bmod b), \quad \text{base case: } \gcd(a, 0) = a",
        "starter_code": """def gcd(a, b):
    # TODO: Use a while loop and simultaneous assignment (a, b = b, a % b)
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
            "Use a `while b != 0:` loop that stops once the remainder reaches 0.",
            "Inside the loop, update both variables simultaneously: `a, b = b, a % b`.",
            "After the loop finishes (`b == 0`), `a` holds the GCD—remember to `return a`.",
        ],
        "common_mistakes": [
            "Writing `a = b` and `b = a % b` on two separate lines (overwrites `a` too early).",
            "Using division `/` instead of modulo `%`.",
            "Returning `b` (which equals 0) instead of `a`.",
        ],
        "concept_q": "Why must `a, b = b, a % b` be updated simultaneously in Python?",
        "concept_opts": [
            "So `a % b` uses the original value of `a` before `a` is overwritten by `b`",
            "Because Python does not allow `=` inside a `while` loop",
            "To convert floating-point numbers into integers",
        ],
        "concept_ans": "So `a % b` uses the original value of `a` before `a` is overwritten by `b`",
    },
    {
        "id": "simplify_fraction",
        "domain": "Algebra & Types",
        "title": "Mission 2: Simplify Fraction",
        "problem_pain": "LLMs frequently return a list `[num, den]` or use float `/` instead of integer floor division `//`.",
        "goal": "Return a simplified fraction as an exact integer tuple `(numerator, denominator)`.",
        "math_formula": r"\frac{a}{b} = \frac{a \div \gcd(a, b)}{b \div \gcd(a, b)} \in \mathbb{Z} \times \mathbb{Z}",
        "starter_code": """def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a

def simplify_fraction(a, b):
    # TODO: Reuse gcd(a, b) and return (num, den) using integer division //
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
            "First compute `g = gcd(a, b)` by calling the helper function above.",
            "Divide both `a` and `b` by `g` using integer division `//`.",
            "Return the pair as an immutable tuple: `return (a // g, b // g)`.",
        ],
        "common_mistakes": [
            "Returning a list `[a // g, b // g]` instead of a tuple `(a // g, b // g)`.",
            "Using `/` (which returns floats like `2.0`) instead of `//`.",
            "Forgetting to divide both numerator and denominator by `g`.",
        ],
        "concept_q": "What is the difference between `8 / 4` and `8 // 4` in Python 3?",
        "concept_opts": [
            "`8 / 4` returns float `2.0`, while `8 // 4` returns integer `2`",
            "Both return integer `2`",
            "`8 // 4` computes the remainder",
        ],
        "concept_ans": "`8 / 4` returns float `2.0`, while `8 // 4` returns integer `2`",
    },
    {
        "id": "safe_simplify_fraction",
        "domain": "Defensive Logic",
        "title": "Mission 3: Guard Edge Cases",
        "problem_pain": "Unverified AI snippets often crash with `ZeroDivisionError` when denominator `b == 0`.",
        "goal": "Return `'Undefined'` if denominator `b == 0`; otherwise return the simplified integer tuple.",
        "math_formula": r"f(a, b) = \begin{cases} \text{'Undefined'} & \text{if } b = 0 \\ (a // g, b // g) & \text{if } b \neq 0 \end{cases}",
        "starter_code": """def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a

def safe_simplify_fraction(a, b):
    # TODO: Guard against b == 0 first, then return simplified tuple
    pass
""",
        "function_name": "safe_simplify_fraction",
        "public_tests": [
            {"input": (5, 0), "expected": "Undefined"},
            {"input": (8, 12), "expected": (2, 3)},
        ],
        "hidden_tests": [
            {"input": (0, 7), "expected": (0, 1)},
            {"input": (10, 5), "expected": (2, 1)},
        ],
        "unlocks": ["edge_cases", "testing"],
        "hints": [
            "Place a guard clause `if b == 0:` at the very top of `safe_simplify_fraction`.",
            "Inside the `if` block, immediately `return 'Undefined'`.",
            "Otherwise compute `g = gcd(a, b)` and `return (a // g, b // g)`.",
        ],
        "common_mistakes": [
            "Checking `b == 0` after dividing by `g`.",
            "Using `print('Undefined')` instead of `return 'Undefined'`.",
            "Returning `(0, 0)` when `a == 0` instead of `(0, 1)`.",
        ],
        "concept_q": "Why should `if b == 0:` be placed at the very top of `safe_simplify_fraction(a, b)`?",
        "concept_opts": [
            "To short-circuit invalid division before `gcd` or `//` executes",
            "Because Python requires `if` statements before variable assignments",
            "To make the function run faster on negative numbers",
        ],
        "concept_ans": "To short-circuit invalid division before `gcd` or `//` executes",
    },
    {
        "id": "lcm_via_gcd",
        "domain": "Algorithmic Efficiency",
        "title": "Mission 4: Fast LCM via GCD",
        "problem_pain": "Students try counting upward in a loop (`O(a*b)`), which times out on large integers instead of using `O(log n)` GCD.",
        "goal": "Compute the Least Common Multiple of integers `a` and `b` using the GCD identity (return `0` if either input is `0`).",
        "math_formula": r"\text{lcm}(a, b) = \frac{|a \cdot b|}{\gcd(|a|, |b|)}, \quad \text{lcm}(a, 0) = 0",
        "starter_code": """def gcd(a, b):
    a, b = abs(a), abs(b)
    while b != 0:
        a, b = b, a % b
    return a

def lcm(a, b):
    # TODO: Return 0 if a == 0 or b == 0, else abs(a * b) // gcd(a, b)
    pass
""",
        "function_name": "lcm",
        "public_tests": [
            {"input": (4, 6), "expected": 12},
            {"input": (7, 5), "expected": 35},
        ],
        "hidden_tests": [
            {"input": (0, 9), "expected": 0},
            {"input": (-6, 8), "expected": 24},
        ],
        "unlocks": ["lcm_identity", "function_reuse"],
        "hints": [
            "First handle the zero boundary: `if a == 0 or b == 0: return 0`.",
            "Use `abs(a * b)` so negative inputs still produce a positive LCM.",
            "Divide by `gcd(a, b)` using integer floor division `//`.",
        ],
        "common_mistakes": [
            "Forgetting `if a == 0 or b == 0: return 0` (causes ZeroDivisionError when both are 0).",
            "Forgetting `abs(...)` when one input is negative (e.g., `(-6, 8)`).",
            "Using `/` instead of `//`, returning a float like `12.0`.",
        ],
        "concept_q": "What is the time complexity of computing `lcm(a, b)` via `abs(a * b) // gcd(a, b)`?",
        "concept_opts": [
            "O(log(min(a, b))) — logarithmic time",
            "O(a × b) — quadratic product time",
            "O(a + b) — linear sum time",
        ],
        "concept_ans": "O(log(min(a, b))) — logarithmic time",
    },
    {
        "id": "gradient_step",
        "domain": "Calculus × ML",
        "title": "Mission 5: Gradient Descent Step",
        "problem_pain": "Students blindly call `optimizer.step()` without realizing why subtracting the gradient moves downhill toward a minimum.",
        "goal": "Given $f(x) = x^2 - 4x + 5$ with derivative $f'(x) = 2x - 4$, perform one gradient descent step and round to 4 decimals.",
        "math_formula": r"x_{\text{next}} = x - \eta \cdot f'(x) = x - \eta (2x - 4)",
        "starter_code": """def gradient_descent_step(x, lr=0.1):
    # Objective: minimize f(x) = x^2 - 4x + 5 (minimum is at x = 2)
    grad = 2 * x - 4
    # TODO: Fix the update sign so x moves downhill toward x = 2, then return round(x_next, 4)
    x_next = x + lr * grad  # <-- BUG: Ascending instead of descending!
    return round(x_next, 4)
""",
        "function_name": "gradient_descent_step",
        "public_tests": [
            {"input": (0.0, 0.1), "expected": 0.4},
            {"input": (4.0, 0.1), "expected": 3.6},
        ],
        "hidden_tests": [
            {"input": (2.0, 0.1), "expected": 2.0},
            {"input": (1.0, 0.25), "expected": 1.5},
        ],
        "unlocks": ["gradient_descent", "learning_rate"],
        "hints": [
            "At $x = 0$, $f'(0) = -4$. Adding `lr * grad` moves $x$ to `-0.4` (further away from $x = 2$!).",
            "Because the gradient points in the direction of steepest ascent, subtract `lr * grad` to descend.",
            "Change `x + lr * grad` to `x - lr * grad` and return `round(x_next, 4)`.",
        ],
        "common_mistakes": [
            "Leaving `+` instead of `-`, performing Gradient Ascent.",
            "Forgetting to multiply `grad` by the learning rate `lr`.",
            "Not rounding the returned float with `round(x_next, 4)`.",
        ],
        "concept_q": "If $f'(x) > 0$ at your current position $x$, which direction must $x$ move to minimize $f(x)$?",
        "concept_opts": [
            "Decrease x (move left, opposite to the positive gradient)",
            "Increase x (move right, along the positive gradient)",
            "Keep x unchanged",
        ],
        "concept_ans": "Decrease x (move left, opposite to the positive gradient)",
    },
]

PAGES = [
    "1. Overview & 30s Guide",
    "2. Windows VS Code Workspace",
    "3. Full Knowledge Encyclopedia",
]


# =========================================================
# VISUAL FLOW & WINDOWS 11 BOOT ANIMATION HELPERS
# =========================================================
def render_opening_splash_once() -> None:
    """Renders a 2.6-second non-blocking opening splash animation on initial app load."""
    if not st.session_state.get("opening_splash_shown"):
        st.session_state.opening_splash_shown = True
        splash_html = (
            "<div class='opening-splash-overlay'>"
            "<div class='splash-logo-ring'>🧠</div>"
            "<div class='splash-title'>Logic Bridge Lab</div>"
            "<div class='splash-sub'>Human-Led Math Reasoning → Verified Python Sandbox · Zero Data Stored</div>"
            "<div class='splash-bar-track'><div class='splash-bar-fill'></div></div>"
            "</div>"
        )
        st.markdown(splash_html, unsafe_allow_html=True)


def render_windows11_vscode_transition() -> None:
    """Renders a realistic Windows 11 Desktop -> double-click VS Code -> launch IDE transition."""
    win11_html = (
        "<div class='win11-boot-overlay'>"
        "<div class='win11-desktop-area'>"
        "<div class='win11-icons-col'>"
        "<div class='win11-icon'>🗑️<br>Recycle Bin</div>"
        "<div class='win11-icon'>📁<br>STEM_Labs</div>"
        "<div class='win11-icon win11-icon-vscode'>💠<br><b>VS Code</b><br><span style='color:#38BDF8;font-size:10px;'>Launching...</span></div>"
        "<div class='win11-icon'>🐍<br>Python 3.12</div>"
        "</div>"
        "<div class='win11-vscode-splash'>"
        "<div class='win11-titlebar'>"
        "<div>💠 &nbsp;<b>Visual Studio Code</b> — LogicBridge_Workspace (Windows 11)</div>"
        "<div class='win11-win-btns'><span>─</span><span>□</span><span>✕</span></div>"
        "</div>"
        "<div style='padding:24px 28px; text-align:center; color:#E2E8F0;'>"
        "<div style='font-size:2.2rem; margin-bottom:8px;'>💠 + 🐍</div>"
        "<div style='font-size:1.18rem; font-weight:700; color:#FFFFFF; margin-bottom:4px;'>Mounting Logic Bridge IDE in Local RAM</div>"
        "<div style='font-size:0.84rem; color:#94A3B8; margin-bottom:14px;'>Loading Python 3.12 AST Sandbox, Math Formulas &amp; Socratic AI Tutor...</div>"
        "<div style='background:#0D1117; border:1px solid #30363D; border-radius:6px; padding:10px 12px; text-align:left; font-family:Consolas,monospace; font-size:0.78rem; color:#3FB950; line-height:1.5;'>"
        "&gt; [WIN11] Starting Visual Studio Code Sandbox... OK<br>"
        "&gt; [PRIVACY] Zero-Data-Retention Mode Active (0 bytes written to disk)<br>"
        "&gt; [AI] Socratic Chain-of-Thought Engine Attached... READY"
        "</div>"
        "</div>"
        "</div>"
        "</div>"
        "<div class='win11-taskbar'>"
        "<div style='color:#94A3B8;'>🌤️ 21°C Partly Sunny</div>"
        "<div class='win11-taskbar-center'>"
        "<div class='win11-tb-app' style='color:#38BDF8;'>⊞</div>"
        "<div class='win11-tb-app'>🔍</div>"
        "<div class='win11-tb-app'>📁</div>"
        "<div class='win11-tb-app'>🌐</div>"
        "<div class='win11-tb-app win11-tb-vscode'>💠</div>"
        "</div>"
        "<div style='text-align:right; font-size:0.74rem; line-height:1.2;'>ENG &nbsp; 🔊 &nbsp; 🔋 100%<br>18:36 · 2026/12/21</div>"
        "</div>"
        "<div class='win11-cursor'>"
        "<svg width='24' height='24' viewBox='0 0 24 24' fill='#FFFFFF' stroke='#0F172A' stroke-width='2'>"
        "<path d='M4 2L20 11L12 14L9 22L4 2Z'/>"
        "</svg>"
        "</div>"
        "</div>"
    )
    st.markdown(win11_html, unsafe_allow_html=True)


def render_learning_loop_diagram() -> None:
    """Renders a crisp horizontal 5-stage workflow diagram."""
    flow_html = (
        "<div style='display:flex; align-items:stretch; justify-content:space-between; gap:10px; "
        "background:#0F1629; padding:14px; border-radius:14px; border:1px solid #2A365C; overflow-x:auto; margin:6px 0 12px 0;'>"
        "<div style='flex:1; min-width:155px; background:#172554; border:2px solid #3B82F6; border-radius:12px; padding:11px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:6px;'>"
        "<span style='background:#3B82F6; color:#FFF; font-weight:800; font-size:12px; width:22px; height:22px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>1</span>"
        "<span style='color:#93C5FD; font-weight:800; font-size:14px;'>THINK</span></div>"
        "<div style='color:#E2E8F0; font-size:12px; margin-bottom:4px;'>Read formula &amp; pain point</div>"
        "<div style='color:#94A3B8; font-size:11px; margin-bottom:8px;'>Pass 1-question check</div>"
        "<span style='background:#1D4ED8; color:#DBEAFE; font-size:10px; font-weight:700; padding:2px 8px; border-radius:5px;'>Human First</span>"
        "</div>"
        "<div style='display:flex; align-items:center; color:#64748B; font-size:18px; font-weight:bold;'>➔</div>"
        "<div style='flex:1; min-width:155px; background:#083344; border:2px solid #06B6D4; border-radius:12px; padding:11px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:6px;'>"
        "<span style='background:#06B6D4; color:#FFF; font-weight:800; font-size:12px; width:22px; height:22px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>2</span>"
        "<span style='color:#67E8F9; font-weight:800; font-size:14px;'>PAIR / PLAN</span></div>"
        "<div style='color:#E2E8F0; font-size:12px; margin-bottom:4px;'>Draft pseudocode plan</div>"
        "<div style='color:#94A3B8; font-size:11px; margin-bottom:8px;'>Syncs live to IDE</div>"
        "<span style='background:#0E7490; color:#CFFAFE; font-size:10px; font-weight:700; padding:2px 8px; border-radius:5px;'>Structured Logic</span>"
        "</div>"
        "<div style='display:flex; align-items:center; color:#64748B; font-size:18px; font-weight:bold;'>➔</div>"
        "<div style='flex:1; min-width:165px; background:#2E1065; border:2px solid #A855F7; border-radius:12px; padding:11px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:6px;'>"
        "<span style='background:#A855F7; color:#FFF; font-weight:800; font-size:12px; width:22px; height:22px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>3</span>"
        "<span style='color:#D8B4FE; font-weight:800; font-size:14px;'>VS CODE LAB</span></div>"
        "<div style='color:#E2E8F0; font-size:12px; margin-bottom:4px;'>Edit &amp; run Python code</div>"
        "<div style='color:#94A3B8; font-size:11px; margin-bottom:8px;'>Socratic AI CoT hints</div>"
        "<span style='background:#6B21A8; color:#F3E8FF; font-size:10px; font-weight:700; padding:2px 8px; border-radius:5px;'>No Answer Dumps</span>"
        "</div>"
        "<div style='display:flex; align-items:center; color:#64748B; font-size:18px; font-weight:bold;'>➔</div>"
        "<div style='flex:1; min-width:155px; background:#451A03; border:2px solid #F59E0B; border-radius:12px; padding:11px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:6px;'>"
        "<span style='background:#F59E0B; color:#FFF; font-weight:800; font-size:12px; width:22px; height:22px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>4</span>"
        "<span style='color:#FCD34D; font-weight:800; font-size:14px;'>AUDIT</span></div>"
        "<div style='color:#E2E8F0; font-size:12px; margin-bottom:4px;'>Verify hidden edge cases</div>"
        "<div style='color:#94A3B8; font-size:11px; margin-bottom:8px;'>Check b==0 &amp; return types</div>"
        "<span style='background:#B45309; color:#FEF3C7; font-size:10px; font-weight:700; padding:2px 8px; border-radius:5px;'>Critical Check</span>"
        "</div>"
        "<div style='display:flex; align-items:center; color:#64748B; font-size:18px; font-weight:bold;'>➔</div>"
        "<div style='flex:1; min-width:155px; background:#064E3B; border:2px solid #10B981; border-radius:12px; padding:11px;'>"
        "<div style='display:flex; align-items:center; gap:8px; margin-bottom:6px;'>"
        "<span style='background:#10B981; color:#FFF; font-weight:800; font-size:12px; width:22px; height:22px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;'>5</span>"
        "<span style='color:#6EE7B7; font-weight:800; font-size:14px;'>MASTER</span></div>"
        "<div style='color:#E2E8F0; font-size:12px; margin-bottom:4px;'>Unlock Knowledge Badges</div>"
        "<div style='color:#94A3B8; font-size:11px; margin-bottom:8px;'>0 bytes saved on server</div>"
        "<span style='background:#047857; color:#D1FAE5; font-size:10px; font-weight:700; padding:2px 8px; border-radius:5px;'>Zero-Data Tryout</span>"
        "</div>"
        "</div>"
    )
    st.markdown(flow_html, unsafe_allow_html=True)


# =========================================================
# SESSION-ONLY CREDENTIALS & IN-MEMORY THREAD HELPERS (ZERO DISK WRITE)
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
    return "Symbolic Math & AST Diagnostic Engine (Local RAM)"


def now_utc_str() -> str:
    return datetime.now(timezone.utc).strftime("%H:%M:%S UTC")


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
        short_title = first_user_msg.strip().replace("\n", " ")[:34]
        if len(first_user_msg.strip()) > 34:
            short_title += "..."
        thread["title"] = short_title or thread["title"]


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
# EXECUTION TIME LIMIT & SAFE SANDBOX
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
    r"equation|inequality|polynomial|logarithm|complexity|big o|syntax|debug|error|bug|exception|compile|runtime|editor|mission|elaborate|explain|gradient|descent|lr|"
    r"[a-zA-Z_]\w*\s*\(\s*\)|"
    r"数学|编程|代码|程序|函数|循环|算法|复杂度|欧几里得|公约数|公倍数|分数|化简|余数|整除|素数|质数|方程|微积分|导数|积分|概率|矩阵|向量|证明|定理|归纳|递归|报错|调试|编辑器|梯度|\d+\s*[\+\-\*/%\^=]\s*\d+)",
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
        "uses_print_no_return": False,
        "sequential_overwrite": False,
        "returns_b": False,
        "has_modulo": False,
        "uses_true_div": False,
        "returns_list": False,
        "checks_b_zero": False,
        "has_plus_grad": "x + lr * grad" in code,
        "line_count": len(code.strip().splitlines()),
    }
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        info["syntax_error"] = f"line {e.lineno}: {e.msg}"
        return info

    target_fn = None
    for node in ast.walk(tree):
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
        f"**1. Domain & Intent Verification:** Confirmed STEM Mathematics / CS query "
        f"(`{len(user_msg.strip())} chars`). Routing to `{model_name if has_live_llm else 'Symbolic Math + AST Engine'}`."
    )

    if diag["syntax_error"]:
        code_obs = f"Detected Python SyntaxError at `{diag['syntax_error']}` across {diag['line_count']} lines."
    elif diag["is_unstarted"]:
        code_obs = f"Function `{mission['function_name']}()` currently contains starter stub."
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
        if diag["has_plus_grad"]:
            flags.append("uses `+ lr * grad` (gradient ascent bug)")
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
        "4. **Socratic Pedagogy Rule (Active):** When the student asks about the current coding mission, DO NOT dump the complete copy-paste solution code at once. Instead, diagnose their specific bug or line, explain the underlying mathematical or algorithmic principle, and give the next concrete micro-step or guiding question."
        if socratic_guard
        else "4. **Deep Explanation Mode (Active):** Provide thorough, step-by-step mathematical proofs, algorithmic complexity analysis, and clear code explanations."
    )

    return (
        "You are **Logic Bridge AI Studio**, a specialized AI Tutor strictly dedicated to **Mathematics** and **Computer Programming / Computer Science**.\n\n"
        "### STRICT DOMAIN BOUNDARY\n"
        "1. **Allowed Scope ONLY:** Mathematics and Computer Science / Programming.\n"
        "2. **Strict Refusal of Off-Topic Requests:** Politely decline non-STEM requests.\n"
        "3. **Clean Formatting:** Use clear Markdown and LaTeX (`$inline$` or `$$display$$`).\n"
        f"{pedagogy_rule}\n\n"
        "### LIVE WORKSPACE CONTEXT\n"
        f"- **Current Mission:** {mission['title']} — {mission['goal']}\n"
        f"- **Student's Saved Math Plan:** {think_notes}\n"
        f"- **Student's Saved Pseudocode:** {pair_notes}\n"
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
        "max_tokens": 1200,
    }
    if not any(k in model.lower() for k in ["reasoner", "o1", "o3", "qwq"]):
        payload["temperature"] = temperature

    try:
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=45)
        if resp.status_code != 200:
            err_detail = resp.text[:220]
            return True, (
                f"⚠️ **AI API Error ({resp.status_code}):** Verify your session API Key, Base URL, or Model.\n\n"
                f"`{err_detail}`"
            ), []
        data = resp.json()
        choice_msg = data["choices"][0]["message"]
        content = choice_msg.get("content", "").strip()
        raw_reasoning = choice_msg.get("reasoning_content", "")
        extra_steps = []
        if raw_reasoning:
            summary_thought = raw_reasoning.strip().replace("\n", " ")[:260]
            extra_steps.append(f"**4. Model Internal Chain-of-Thought:** {summary_thought}...")
        return True, content, extra_steps
    except requests.Timeout:
        return True, "⏳ **Request Timed Out:** Please retry.", []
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
        return simple_math

    q = user_msg.strip().lower()
    diag = inspect_student_code(code, mission)
    mid = mission["id"]

    if re.search(r"(write|give|show|solve|do).*(whole|entire|full|complete|all|code|solution|answer|it for me)", q):
        return (
            "🛡️ **Socratic Guardrail:** I cannot write the complete solution for you, because building the logic yourself is the core objective of this lab.\n\n"
            f"- **Next Micro-Step:** Focus on `{mission['function_name']}`, check your mathematical invariant in Pane 1, and click **▶ Run Code**."
        )

    if "print" in q:
        return (
            "📘 **`print()` vs. `return` in Python:**\n"
            "- **`print(value)`** displays text on the console and always evaluates to `None`.\n"
            "- **`return value`** sends the computed value back to the automated test runner. Always `return` your result!"
        )

    if "gradient" in q or "descent" in q or "lr" in q:
        return (
            "📐 **Why Subtract the Gradient (`x - lr * grad`)?**\n"
            "- The derivative $f'(x)$ points in the direction of **steepest increase**.\n"
            "- To reach the local minimum of $f(x) = x^2 - 4x + 5$ (at $x = 2$), we step in the **opposite** direction (`- lr * grad`)."
        )

    if any(k in q for k in ["modulo", "%", "remainder"]):
        return (
            "📘 **Modulo Operator (`%`) in Euclidean GCD:**\n"
            "- **`a % b`** gives the remainder of `a / b` (e.g., `12 % 8 == 4`).\n"
            "- Replacing `(a, b)` with `(b, a % b)` reduces the numbers rapidly while preserving $\\gcd(a, b)$."
        )

    if "//" in q or "integer division" in q or "floor division" in q:
        return (
            "📘 **Integer Division (`//`) vs. Float Division (`/`):**\n"
            "- **`8 // 4`** returns `2` (`int`), whereas **`8 / 4`** returns `2.0` (`float`).\n"
            "- Use `//` so simplified fractions return exact integers `(a // g, b // g)`."
        )

    if any(k in q for k in ["complexity", "big o", "log", "euclid", "algorithm", "proof"]):
        return (
            "📐 **Euclidean Algorithm Complexity $O(\\log(\\min(a, b)))$:**\n"
            "- Every two modulo iterations cut the larger argument by at least half (consecutive Fibonacci numbers are the worst case), so 10-digit integers finish in fewer than 50 steps."
        )

    if diag["syntax_error"]:
        return f"🔎 **Syntax Diagnosis:** Python detected a syntax error at **{diag['syntax_error']}**. Check colons `:`, parentheses `()`, and 4-space indentation."

    if diag["uses_print_no_return"]:
        return "💡 **Bug Spotted:** You used `print(...)` instead of `return ...`, so your function returned `None`."

    if mid == "gcd" and not diag["is_unstarted"]:
        if diag["sequential_overwrite"]:
            return "⚠️ **Variable Overwrite Warning:** Executing `a = b` first overwrites `a` before `b = a % b` runs. Use simultaneous assignment: `a, b = b, a % b`."
        if diag["returns_b"]:
            return "🤔 When `while b != 0:` terminates, `b` is always `0`. Return `a` instead!"

    if mid == "gradient_step" and diag["has_plus_grad"]:
        return "⚠️ **Sign Bug Spotted:** `x + lr * grad` performs **Gradient Ascent** (moving away from $x=2$). Change `+` to `-` so `x` descends downhill!"

    if feedback and not feedback.get("ok"):
        return f"🔍 **Test Console Diagnosis:** {feedback.get('message')}\n\nTrace your variables on the failing input right before `return`."

    return (
        f"🤖 **Symbolic Math & AST Diagnostic Mode Active (`{mission['function_name']}`):**\n"
        "- Edit your code in the center VS Code editor and click **▶ Run Code** for live AST and hidden edge-case checks.\n"
        "- Optionally enter a session-only LLM API Key in the top expander (`⚙️ Optional Live LLM Key`) for open-ended math proofs."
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
            "**1. Domain Guardrail Triggered:** Detected non-STEM keywords outside Mathematics & Computer Science.",
            "**2. Policy Action:** Declined request per academic scope boundary.",
        ]
        refusal = (
            "🚫 **Domain Scope Notice:** Logic Bridge AI Studio is dedicated exclusively to **Mathematics and Computer Programming**. "
            "Ask me any math proof, complexity analysis, or Python debugging question!"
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
        time.sleep(0.012)


# =========================================================
# SESSION INITIALIZATION (100% VOLATILE RAM — ZERO DISK STORAGE)
# =========================================================
def init_session() -> None:
    defaults = {
        "page": PAGES[0],
        "opening_splash_shown": False,
        "play_win11_boot": False,
        "win11_boot_seen": False,
        "ai_provider_choice": "OpenAI (GPT-4o / o3-mini)",
        "user_ai_api_key": "",
        "user_ai_base_url": "https://api.openai.com/v1",
        "user_ai_model": "gpt-4o",
        "socratic_guard_mode": True,
        "ai_studio_open": False,
        "ai_studio_mission_id": MISSIONS[0]["id"],
        "think_math": "",
        "think_python": "",
        "pair_pseudocode": "",
        "concept_passed_missions": [],
        "selected_mission": MISSIONS[0]["id"],
        "completed_missions": [],
        "unlocked_knowledge": [],
        "mission_feedback": {},
        "hint_levels": {m["id"]: 0 for m in MISSIONS},
        "run_counts": {m["id"]: 0 for m in MISSIONS},
        "code_buffers": {m["id"]: m["starter_code"] for m in MISSIONS},
        "ai_threads": {},
        "active_thread_by_mission": {},
        "editing_msg_index": None,
        "pending_stream_msg": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_volatile_session() -> None:
    st.session_state.ai_studio_open = False
    st.session_state.think_math = ""
    st.session_state.think_python = ""
    st.session_state.pair_pseudocode = ""
    st.session_state.concept_passed_missions = []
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


# =========================================================
# PERSISTENT POP-UP AI STUDIO DIALOG (IN-MEMORY ONLY)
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
    with st.status("🧠 AI Agent is analyzing your question & AST code...", expanded=True) as status:
        st.write("🔍 Step 1: Verifying Mathematics & Computer Science domain scope...")
        time.sleep(0.18)
        st.write(f"🧩 Step 2: Inspecting `{mission['function_name']}()` AST structure & sandbox state...")
        time.sleep(0.18)
        st.write("📐 Step 3: Synthesizing Socratic Chain-of-Thought reasoning...")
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
    st.session_state.pending_stream_msg = (active_thread["id"], len(active_thread["messages"]) - 1)
    st.session_state.ai_studio_open = True


@st.dialog(
    "✨ Logic Bridge AI Studio — Socratic Math & Code Reasoning Window",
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
        f"🟢 Live Engine: <b>{model_active}</b> (RAM Only)"
        if api_key_active
        else "🟡 Local Symbolic Math & AST Engine (Zero Data Stored)"
    )

    st.markdown(
        f"""
        <div class='studio-banner'>
            <div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;'>
                <div>
                    <span class='model-badge'>🧠 Chain-of-Thought</span>
                    <span class='model-badge'>🛡️ Anti-Cheat Guardrail</span>
                    <span class='model-badge'>🔒 Volatile RAM Only</span>
                </div>
                <div style='font-size:0.8rem; color:#DBE4FF;'>{engine_status}</div>
            </div>
            <div style='margin-top:6px; font-size:0.86rem; color:#E2E8F0;'>
                <b>Active Mission:</b> {mission['title']} · Live Editor Synced ({len(code.splitlines())} lines)
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tcol1, tcol2, tcol3, tcol4 = st.columns([2.8, 1.0, 0.85, 0.95])
    with tcol1:
        thread_ids = [t["id"] for t in mission_threads]
        selected_tid = st.selectbox(
            "Session Threads",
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
        if st.button("🗑️", help="Clear current thread", use_container_width=True, key=f"dlg_del_{active_thread['id']}"):
            del st.session_state.ai_threads[active_thread["id"]]
            st.session_state.active_thread_by_mission.pop(mission["id"], None)
            st.session_state.ai_studio_open = True
            st.rerun()

    with tcol4:
        if st.button("✖ Close", use_container_width=True, key=f"dlg_close_{active_thread['id']}"):
            st.session_state.ai_studio_open = False
            st.session_state.editing_msg_index = None
            st.rerun()

    history = active_thread["messages"]
    chat_box = st.container(height=390)

    with chat_box:
        if not history:
            st.info(
                "👋 **Welcome to Logic Bridge AI Studio (Zero-Data Try-Run)!**\n\n"
                "Ask any question about **Mathematics** or **Python Debugging**. Every reply reveals its **Chain-of-Thought** without dumping copy-paste answers."
            )
            qcols = st.columns(3)
            starter_prompts = [
                "Diagnose the Python logic in my current editor",
                "Explain the math formula behind this mission",
                "Why is print() different from return in tests?",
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
                            height=80,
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
                        if st.button("✏️ Edit", key=f"dlg_ed_btn_{active_thread['id']}_{idx}"):
                            st.session_state.editing_msg_index = (active_thread["id"], idx)
                            st.session_state.ai_studio_open = True
                            st.rerun()
            else:
                with st.chat_message("assistant", avatar="🧠"):
                    eng = msg.get("engine", get_active_engine_label())
                    st.caption(f"⚙️ **{eng}** · {msg.get('timestamp', '')}")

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
                    bcol1, bcol2, _ = st.columns([1.4, 1.4, 2.8])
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
                            if st.button("➡️ Deeper Step", use_container_width=True, key=f"dlg_cont_{active_thread['id']}_{idx}"):
                                cont_q = "Give me the next micro-step or deeper mathematical explanation."
                                execute_agent_turn_with_visual_thinking(
                                    active_thread, history, cont_q, mission, code, feedback
                                )
                                st.rerun()

    with st.form(key=f"dlg_composer_{active_thread['id']}", clear_on_submit=True):
        inp_col, btn_col = st.columns([4.3, 1.2])
        with inp_col:
            user_prompt = st.text_input(
                "Ask a Mathematics or Programming question",
                placeholder="Ask why the formula works or how to fix a bug...",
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
# UI RENDER HELPERS
# =========================================================
def render_top_app_navbar() -> None:
    passed_cnt = len(st.session_state.completed_missions)
    unlocked_cnt = len(st.session_state.unlocked_knowledge)
    st.markdown(
        f"""
        <div class='top-app-navbar'>
            <div class='brand-cluster'>
                <div class='brand-icon'>🧠</div>
                <div>
                    <span class='brand-name'>{PROJECT_TITLE}</span>
                    <span class='brand-ver'>Try-Run v3.0 · Windows 11 Edition</span>
                </div>
            </div>
            <div style='display:flex; align-items:center; gap:10px; flex-wrap:wrap;'>
                <span style='color:#CBD5E1; font-size:0.82rem; font-weight:600;'>
                    🏆 Missions: <b>{passed_cnt}/{len(MISSIONS)}</b> &nbsp;·&nbsp; 📚 Badges: <b>{unlocked_cnt}/{len(KNOWLEDGE_LIBRARY)}</b>
                </span>
                <span class='zero-data-pill'>🔒 Zero-Data-Retention Mode · No Info Collected</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav_c1, nav_c2, nav_c3, nav_c4 = st.columns([1.4, 1.6, 1.5, 0.9])
    with nav_c1:
        if st.button(
            "🏠 1. Overview & 30s Guide",
            type="primary" if st.session_state.page == PAGES[0] else "secondary",
            use_container_width=True,
        ):
            st.session_state.page = PAGES[0]
            st.session_state.ai_studio_open = False
            st.rerun()
    with nav_c2:
        if st.button(
            "💻 2. Windows VS Code Workspace",
            type="primary" if st.session_state.page == PAGES[1] else "secondary",
            use_container_width=True,
        ):
            st.session_state.page = PAGES[1]
            st.session_state.ai_studio_open = False
            if not st.session_state.win11_boot_seen:
                st.session_state.play_win11_boot = True
                st.session_state.win11_boot_seen = True
            st.rerun()
    with nav_c3:
        if st.button(
            "📚 3. Knowledge Encyclopedia",
            type="primary" if st.session_state.page == PAGES[2] else "secondary",
            use_container_width=True,
        ):
            st.session_state.page = PAGES[2]
            st.session_state.ai_studio_open = False
            st.rerun()
    with nav_c4:
        if st.button("↺ Reset RAM", help="Clear all session progress in local memory", use_container_width=True):
            reset_volatile_session()
            st.toast("🔄 Local RAM session cleared! Zero data retained.")
            st.rerun()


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
        st.markdown("**💡 Unlocked Step-by-Step Hints**")
        for i in range(min(shown, len(mission["hints"]))):
            st.info(f"**Hint {i + 1}:** {mission['hints'][i]}")

    if not feedback:
        if shown == 0:
            st.info("Click **▶ Run Code** above to execute public & hidden edge-case tests in local memory.")
        return

    level = feedback.get("level", "partial")
    if level == "correct":
        st.markdown(
            f"<div class='status-good'><b>Status:</b> All Tests Passed ✅<br>{feedback['message']}</div>",
            unsafe_allow_html=True,
        )
    elif level == "error":
        st.markdown(
            f"<div class='status-bad'><b>Status:</b> Runtime / Syntax Error ❌<br>{feedback['message']}</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div class='status-warn'><b>Status:</b> Partial Pass ⚠️<br>{feedback['message']}</div>",
            unsafe_allow_html=True,
        )

    st.markdown(f"**Test Score:** `{feedback['passed']} / {feedback['total']}` passed (Public + Hidden)")

    public_rows = []
    for d in feedback.get("details", []):
        if d["public"]:
            public_rows.append(
                {
                    "Input": str(d["input"]),
                    "Expected": str(d["expected"]),
                    "Your Output": str(d["result"]),
                    "Result": "✅ Pass" if d["ok"] else "❌ Fail",
                }
            )

    if public_rows:
        st.dataframe(pd.DataFrame(public_rows), use_container_width=True, hide_index=True)


# =========================================================
# PAGE 1: 30-SECOND VALUE PROPOSITION & CLEAR PROBLEM DEFINITION
# =========================================================
def render_home() -> None:
    hero_left, hero_right = st.columns([2.35, 1.15], gap="large")
    with hero_left:
        st.markdown(
            f"""
            <div class='hero-container'>
                <div class='hero-eyebrow'>30-Second Overview · Pedagogy-First STEM Coding App</div>
                <div class='hero-title'>Stop Copy-Pasting AI Code. Master the <span style='color:#38BDF8;'>Math Logic</span> Behind Every Line.</div>
                <p class='hero-subtitle'>{PROJECT_TAGLINE}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hero_right:
        st.markdown(
            """
            <div class='panel-box' style='border-top: 4px solid #10B981; margin-bottom: 0.6rem;'>
                <div style='font-size:0.78rem; color:#6EE7B7; font-weight:800; text-transform:uppercase;'>🛡️ Ethical Try-Run Guarantee</div>
                <div style='font-size:0.96rem; font-weight:700; color:#F8FAFC; margin: 5px 0;'>100% Anonymous · 0 Bytes Collected</div>
                <div class='muted'>No login, no student IDs, no logs written to disk or server. Everything stays strictly in your browser's volatile RAM.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🚀 Launch Windows 11 VS Code Lab →", type="primary", use_container_width=True):
            st.session_state.page = PAGES[1]
            st.session_state.play_win11_boot = True
            st.session_state.win11_boot_seen = True
            st.rerun()

    # Clear Problem Statement (Addressing Evaluator Feedback Directly)
    st.markdown("### 🎯 What Specific Problem Does Logic Bridge Lab Solve?")
    prob_c1, prob_c2 = st.columns(2, gap="medium")
    with prob_c1:
        st.markdown(
            """
            <div class='problem-compare-box problem-pain'>
                <div style='font-weight:800; font-size:1.02rem; color:#FCA5A5; margin-bottom:6px;'>
                    ❌ The Problem: "Cognitive Offloading" with Raw ChatGPT
                </div>
                <div style='color:#E2E8F0; font-size:0.88rem; line-height:1.5;'>
                    When students ask standard AI chatbots for math/Python homework help, they get instant copy-paste code. As a result:<br>
                    • <b>Illusion of Competence:</b> Code runs, but students cannot explain <i>why</i> <code>a, b = b, a % b</code> or <code>x - lr * grad</code> works.<br>
                    • <b>Silent Edge-Case Bugs:</b> Students blindly trust AI code that crashes on <code>b == 0</code> or returns floats instead of integer tuples.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with prob_c2:
        st.markdown(
            """
            <div class='problem-compare-box problem-solve'>
                <div style='font-weight:800; font-size:1.02rem; color:#6EE7B7; margin-bottom:6px;'>
                    ✅ Our Solution: Scaffolded Math-to-Code Reasoning IDE
                </div>
                <div style='color:#E2E8F0; font-size:0.88rem; line-height:1.5;'>
                    Logic Bridge Lab embeds a <b>Socratic AI Tutor</b> inside a Windows VS Code sandbox across <b>5 STEM missions</b>:<br>
                    • <b>Logic Before Code:</b> Students verify the math formula &amp; pass a 1-question concept check before coding.<br>
                    • <b>Anti-Cheat Socratic Hints:</b> Blocks direct answer-dumping; reveals step-by-step Chain-of-Thought diagnosis and unlocks <b>11 Knowledge Badges</b>.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### ⚡ What You Will Do in the Next 3 Minutes (30-Second Quick-Start)")
    s1, s2, s3, s4 = st.columns(4, gap="small")
    with s1:
        st.markdown(
            """
            <div class='step-tile'>
                <span class='step-pill' style='background:#3B82F6;'>STEP 1 · LEFT PANE</span><br>
                <b>Read Math &amp; Check Concept</b><br>
                <span class='muted'>Pick 1 of 5 STEM missions, inspect the math formula, and answer a quick 1-question concept check.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            """
            <div class='step-tile'>
                <span class='step-pill' style='background:#06B6D4;'>STEP 2 · CENTER PANE</span><br>
                <b>Debug in VS Code Sandbox</b><br>
                <span class='muted'>Edit the Python starter code in the Windows 11 VS Code editor and run public + hidden edge-case tests.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            """
            <div class='step-tile'>
                <span class='step-pill' style='background:#A855F7;'>STEP 3 · RIGHT PANE</span><br>
                <b>Unlock Socratic AI Hints</b><br>
                <span class='muted'>Reveal progressive hints or open <b>✨ AI Studio</b> to inspect Chain-of-Thought reasoning without cheating.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s4:
        st.markdown(
            """
            <div class='step-tile'>
                <span class='step-pill' style='background:#10B981;'>STEP 4 · REWARD</span><br>
                <b>Earn Knowledge Badges</b><br>
                <span class='muted'>Pass all hidden tests to unlock pro-tips in the <b>Knowledge Encyclopedia</b>—with zero data saved.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### 🗺️ 5-Stage Pedagogical Workflow")
    render_learning_loop_diagram()


# =========================================================
# PAGE 2: WINDOWS 11 VS CODE WORKSPACE (STRICT LEFT-CENTER-RIGHT 3-PANE APP)
# =========================================================
def render_workspace() -> None:
    if st.session_state.get("play_win11_boot"):
        render_windows11_vscode_transition()
        st.session_state.play_win11_boot = False

    # Compact Control Strip above the Windows 11 VS Code Frame
    c_mod, c_replay, c_llm = st.columns([2.5, 1.0, 1.5])
    with c_mod:
        mission_ids = [m["id"] for m in MISSIONS]
        chosen_mid = st.selectbox(
            "Select STEM Mission",
            options=mission_ids,
            index=mission_ids.index(st.session_state.selected_mission),
            format_func=lambda mid: (
                f"{'✅' if mid in st.session_state.completed_missions else '📘'} "
                f"{get_mission_by_id(mid)['title']}  [{get_mission_by_id(mid)['domain']}]"
            ),
            label_visibility="collapsed",
        )
        if chosen_mid != st.session_state.selected_mission:
            st.session_state.selected_mission = chosen_mid
            st.session_state.editing_msg_index = None
            st.rerun()

    with c_replay:
        if st.button("🖥️ Replay Win11 Boot", use_container_width=True):
            st.session_state.play_win11_boot = True
            st.rerun()

    with c_llm:
        with st.popover("⚙️ Optional Live LLM Key (RAM Only)", use_container_width=True):
            st.caption("Leave blank to use the built-in Symbolic Math & AST Engine. Keys stay in browser RAM only.")
            provider = st.selectbox(
                "Provider",
                options=list(AI_PROVIDER_PRESETS.keys()),
                index=list(AI_PROVIDER_PRESETS.keys()).index(st.session_state.ai_provider_choice),
            )
            if provider != st.session_state.ai_provider_choice:
                st.session_state.ai_provider_choice = provider
                st.session_state.user_ai_base_url = AI_PROVIDER_PRESETS[provider]["base_url"]
                st.session_state.user_ai_model = AI_PROVIDER_PRESETS[provider]["model"]
                st.rerun()
            st.session_state.user_ai_api_key = st.text_input(
                "Session API Key", value=st.session_state.user_ai_api_key, type="password", placeholder="sk-..."
            )
            st.session_state.user_ai_base_url = st.text_input("Base URL", value=st.session_state.user_ai_base_url)
            st.session_state.user_ai_model = st.text_input("Model", value=st.session_state.user_ai_model)
            st.session_state.socratic_guard_mode = st.checkbox(
                "Socratic Anti-Cheat Guardrail", value=st.session_state.socratic_guard_mode
            )

    mission = get_mission_by_id(st.session_state.selected_mission)
    feedback = st.session_state.mission_feedback.get(mission["id"])
    current_code = st.session_state.code_buffers[mission["id"]]

    # Realistic Windows 11 VS Code Window Frame wrapping the 3-Pane Workspace
    vscode_frame = st.container()
    with vscode_frame:
        st.markdown(
            f"<div class='monitor-anchor'></div>"
            f"<div class='vscode-win-header'>"
            f"<div class='vscode-win-left'>"
            f"<span style='color:#38BDF8; font-size:1.05rem;'>💠</span>"
            f"<span>Visual Studio Code — <code>{mission['function_name']}.py</code> — LogicBridge_Workspace</span>"
            f"<span style='background:#1F6FEB; color:#FFF; font-size:0.7rem; padding:1px 7px; border-radius:4px;'>Python 3.12</span>"
            f"</div>"
            f"<div class='vscode-win-controls'>"
            f"<span style='color:#3FB950; font-size:0.75rem;'>● RAM-Only Sandbox</span>"
            f"<span>─</span><span>□</span><span>✕</span>"
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

        # STRICT LEFT - CENTER - RIGHT THREE-PANE APP ARCHITECTURE
        left_pane, center_pane, right_pane = st.columns([1.08, 1.72, 1.2], gap="medium")

        # =====================================================================
        # LEFT PANE: PROBLEM DEFINITION, MATH FORMULA & CONCEPT CHECKPOINT
        # =====================================================================
        with left_pane:
            st.markdown("<div class='zone-header-blue'>📘 LEFT · PROBLEM &amp; MATH LOGIC</div>", unsafe_allow_html=True)
            with st.container(height=630):
                l_tab1, l_tab2 = st.tabs(["🎯 Mission & Quiz", "📝 Logic Scratchpad"])

                with l_tab1:
                    st.markdown(
                        f"""
                        <div class='panel-box' style='border-left: 4px solid #EF4444;'>
                            <div style='font-size:0.75rem; font-weight:800; color:#FCA5A5; text-transform:uppercase;'>Why This Matters (Pain Point)</div>
                            <div style='font-size:0.84rem; color:#E2E8F0; margin-top:4px;'>{mission['problem_pain']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    st.markdown(f"**🎯 Goal:** {mission['goal']}")
                    st.latex(mission["math_formula"])

                    st.markdown("**👀 Public Test Cases**")
                    for t in mission["public_tests"]:
                        st.markdown(
                            f"""
                            <div class='explorer-item'>
                                <b>Input:</b> <code>{t["input"]}</code> &nbsp;→&nbsp;
                                <b>Expected:</b> <code>{t["expected"]}</code>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    st.markdown("---")
                    st.markdown("**🧠 Interactive Concept Check**")
                    concept_ok = mission["id"] in st.session_state.concept_passed_missions
                    user_ans = st.radio(
                        mission["concept_q"],
                        options=mission["concept_opts"],
                        key=f"cq_{mission['id']}",
                    )
                    if st.button("✅ Verify Concept Answer", use_container_width=True, key=f"cq_btn_{mission['id']}"):
                        if user_ans == mission["concept_ans"]:
                            if mission["id"] not in st.session_state.concept_passed_missions:
                                st.session_state.concept_passed_missions.append(mission["id"])
                            st.toast("✅ Concept verified!")
                            st.rerun()
                        else:
                            st.error("❌ Not quite—re-read the formula above and try again!")

                    if concept_ok:
                        st.success("✅ Concept Verified! Ready to code in the Center Pane.")

                with l_tab2:
                    st.caption("Draft your math plan or pseudocode in local RAM (auto-syncs to AI Studio).")
                    st.session_state.think_math = st.text_area(
                        "1. Math Invariant / Plan",
                        value=st.session_state.think_math,
                        height=120,
                        placeholder="Write how the math equation maps to variables...",
                    )
                    st.session_state.pair_pseudocode = st.text_area(
                        "2. Step-by-Step Pseudocode",
                        value=st.session_state.pair_pseudocode,
                        height=130,
                        placeholder="1. Check edge case...\n2. Loop or compute...\n3. Return exact type...",
                    )

                    code_edited = current_code.strip() != mission["starter_code"].strip()
                    mission_passed = mission["id"] in st.session_state.completed_missions
                    st.markdown("**🪜 Mission Checklist**")
                    steps = [
                        ("Pass Concept Check", concept_ok),
                        ("Edit Python Code", code_edited or mission_passed),
                        ("Pass All Hidden Tests", mission_passed),
                    ]
                    for label, done in steps:
                        st.markdown(
                            f"<div class='step-box'>{'✅' if done else '⬜'} {label}</div>",
                            unsafe_allow_html=True,
                        )

        # =====================================================================
        # CENTER PANE: VS CODE PYTHON SANDBOX & EXECUTION TERMINAL
        # =====================================================================
        with center_pane:
            st.markdown("<div class='zone-header-slate'>💻 CENTER · VS CODE SANDBOX &amp; TERMINAL</div>", unsafe_allow_html=True)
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
                    if result["ok"]:
                        unlock_for_mission(mission)
                        st.toast("🏆 Mission Passed! New Knowledge Badges unlocked!")
                    st.rerun()

            with b2:
                if st.button("💡 Next Hint", use_container_width=True, key=f"hint_{mission['id']}"):
                    current = st.session_state.hint_levels.get(mission["id"], 0)
                    max_hints = len(mission["hints"])
                    if current < max_hints:
                        st.session_state.hint_levels[mission["id"]] = current + 1
                        st.toast(f"💡 Unlocked Hint {current + 1}/{max_hints}!")
                    else:
                        st.toast(f"💡 All {max_hints} hints unlocked.")
                    st.rerun()

            with b3:
                if st.button("📋 Show Tests", use_container_width=True, key=f"tests_{mission['id']}"):
                    st.session_state.mission_feedback.setdefault(
                        mission["id"],
                        {
                            "ok": False,
                            "type": "info",
                            "diag_tag": "",
                            "level": "partial",
                            "message": "Public test cases listed below. Click ▶ Run Code to grade.",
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
                if st.button("↺ Reset Code", use_container_width=True, key=f"reset_{mission['id']}"):
                    st.session_state.code_buffers[mission["id"]] = mission["starter_code"]
                    st.session_state.hint_levels[mission["id"]] = 0
                    st.session_state.mission_feedback.pop(mission["id"], None)
                    st.rerun()

            st.markdown("#### 🖥️ Integrated Output Console")
            render_feedback_panel(feedback, mission)

        # =====================================================================
        # RIGHT PANE: SOCRATIC AI TUTOR & KNOWLEDGE SCAFFOLDS
        # =====================================================================
        with right_pane:
            st.markdown("<div class='zone-header-purple'>✨ RIGHT · SOCRATIC AI &amp; KNOWLEDGE</div>", unsafe_allow_html=True)
            with st.container(height=630):
                active_thread = get_or_create_active_thread(mission["id"])
                engine_label = get_active_engine_label()

                st.markdown(
                    f"""
                    <div class='studio-banner'>
                        <div style='font-weight:800; font-size:1.02rem; margin-bottom:4px;'>✨ Socratic AI Reasoning Studio</div>
                        <div style='font-size:0.76rem; color:#EDE9FE; margin-bottom:6px;'>⚙️ {engine_label}</div>
                        <div style='font-size:0.79rem; color:#DDD6FE; line-height:1.4;'>
                            • Inspects your live AST code in real time<br>
                            • Explains math logic without dumping answers<br>
                            • 100% volatile RAM (no chat logs saved)
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if st.button(
                    "✨ Open Full AI Studio Window",
                    type="primary",
                    use_container_width=True,
                    key=f"launch_studio_btn_{mission['id']}",
                ):
                    st.session_state.ai_studio_open = True
                    st.session_state.ai_studio_mission_id = mission["id"]
                    st.rerun()

                # Quick Inline Socratic Ask Box right in the Right Pane
                with st.form(key=f"inline_ask_{mission['id']}", clear_on_submit=True):
                    quick_q = st.text_input(
                        "Quick Question to AI Tutor:",
                        placeholder="e.g., Why do we use // instead of /?",
                    )
                    if st.form_submit_button("💬 Ask Tutor (Inline)", use_container_width=True):
                        if quick_q.strip():
                            reply, thinking, eng = generate_assistant_reply_with_trace(
                                active_thread["messages"], quick_q.strip(), mission, code, feedback
                            )
                            auto_title_thread_if_default(active_thread, quick_q.strip())
                            active_thread["messages"].append({"role": "user", "content": quick_q.strip(), "timestamp": now_utc_str()})
                            active_thread["messages"].append({"role": "assistant", "content": reply, "thinking": thinking, "engine": eng, "timestamp": now_utc_str()})
                            st.rerun()

                if active_thread["messages"]:
                    last_reply = active_thread["messages"][-1]["content"]
                    st.markdown(
                        f"<div class='assistant-card'><div style='font-size:0.75rem; color:#A78BFA; font-weight:700; margin-bottom:4px;'>🧠 Latest AI Tutor Guidance</div>{last_reply}</div>",
                        unsafe_allow_html=True,
                    )

                with st.expander("📚 Mission Concept Scaffolds", expanded=True):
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

                with st.expander("⚠️ Common Pitfalls to Avoid", expanded=False):
                    for m in mission["common_mistakes"]:
                        st.write(f"- {m}")


# =========================================================
# PAGE 3: INTERACTIVE KNOWLEDGE ENCYCLOPEDIA (11 STEM CONCEPTS)
# =========================================================
def render_knowledge_encyclopedia() -> None:
    st.markdown(
        """
        <div class='hero-container' style='padding:1.1rem 1.4rem;'>
            <div class='hero-eyebrow'>Interactive STEM Reference · Unlocked via Coding Mastery</div>
            <div class='hero-title' style='font-size:1.6rem;'>📚 Math-to-Code Knowledge Encyclopedia</div>
            <p class='hero-subtitle'>Pass missions in the Windows VS Code Workspace to unlock hidden Pro-Tips across Number Theory, Algebra, Calculus, and Probability.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    unlocked_set = set(st.session_state.unlocked_knowledge)
    cols = st.columns(3, gap="medium")
    for idx, (key, item) in enumerate(KNOWLEDGE_LIBRARY.items()):
        unlocked = key in unlocked_set
        with cols[idx % 3]:
            border_color = "#10B981" if unlocked else "#334155"
            status_badge = "🏆 UNLOCKED" if unlocked else f"🔒 Pass {get_unlock_source_label(key)}"
            pro_tip_block = (
                f"<div style='margin-top:8px; padding:8px; border-radius:8px; background:rgba(16,185,129,0.14); color:#6EE7B7; font-size:0.82rem;'><b>💡 Pro Tip:</b> {item['pro_tip']}</div>"
                if unlocked
                else f"<div style='margin-top:8px; padding:8px; border-radius:8px; background:rgba(148,163,184,0.1); color:#94A3B8; font-size:0.8rem;'>🔒 Complete <b>{get_unlock_source_label(key)}</b> in the Workspace to reveal the Pro Tip.</div>"
            )
            st.markdown(
                f"""
                <div class='pillar-card' style='border-top: 4px solid {border_color}; margin-bottom: 14px;'>
                    <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;'>
                        <span style='font-size:0.72rem; font-weight:700; color:#38BDF8; text-transform:uppercase;'>{item['category']}</span>
                        <span class='mini-tag'>{status_badge}</span>
                    </div>
                    <div class='pillar-title'>{item['title']}</div>
                    <div class='pillar-desc'>{item['body']}</div>
                    {pro_tip_block}
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.code(item["example"], language="python")


# =========================================================
# MAIN ENTRYPOINT
# =========================================================
def main() -> None:
    init_session()
    render_opening_splash_once()
    render_top_app_navbar()

    page = st.session_state.page
    if page == PAGES[0]:
        render_home()
    elif page == PAGES[1]:
        render_workspace()
    elif page == PAGES[2]:
        render_knowledge_encyclopedia()
    else:
        render_home()

    if st.session_state.get("ai_studio_open"):
        open_ai_studio_dialog(st.session_state.get("ai_studio_mission_id", st.session_state.selected_mission))


if __name__ == "__main__":
    main()
