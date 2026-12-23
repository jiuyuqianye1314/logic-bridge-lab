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
    page_title="Logic Bridge Lab · 邏輯橋樑實驗室",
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
# - Math mesh wallpaper:   "assets/brecht-corbeel-urorU7bAqrY-unsplash.jpg"
def render_splash_or_transition_hook() -> None:
    """Clean placeholder hook for future splash and transition animations."""
    pass


# =========================================================
# BILINGUAL UI DICTIONARY (ENGLISH + AUTHENTIC HK TRADITIONAL CHINESE)
# =========================================================
I18N: Dict[str, Dict[str, Any]] = {
    "en": {
        "lang_label": "Language / 語言",
        "project_title": (
            "GenAI-Enabled Math to Programming Transition for HK Department of Mathematics "
            "and Information Technology Undergraduates"
        ),
        "ethics_banner": (
            "Offline Pilot Completed · No Ethics Approval for Data Collection · RAM-Only · Zero Participant Data Collected"
        ),
        "ethics_pill": "Team 2635 · Prototype Roadmap (20 Tasks / 50 Prompts)",
        "proto_badge": "Prototype Output · RAM-Only Sandbox",
        "hero_eyebrow": "WHAT YOU DO HERE · NO LOGIN · RAM-ONLY",
        "hero_headline": "Turn mathematical reasoning into working Python—without cognitive overload.",
        "hero_one_liner": (
            "Bridge the <b>Logic-Syntax Gap</b> in <b>1 Bridge Task</b> (~25–30 min): write a short solo plan first "
            "(15-min SRL Contract), test real Python in a VS Code sandbox, and audit every Socratic AI clue as an Active Co-creator."
        ),
        "hero_pills": [
            "1 · 15-min solo Think plan",
            "2 · Code & trace in RAM",
            "3 · Third-Eye Audit & Reflect",
            "5 Prototype Tasks (multi-session)",
        ],
        "start_cta": "🚀 Start Bridge Session (Task 1) →",
        "how_eyebrow": "HOW A SESSION RUNS",
        "how_title": "One bridge task, ~25–30 minutes, three moves.",
        "how_sub": (
            "Start with <b>Task 1</b> now. Five Prototype tasks are available across multiple sessions "
            "(part of a 20-task / 50-prompt Prototype roadmap, not all validated yet)."
        ),
        "moves": [
            {
                "num": "01",
                "step": "5 MIN · MATHEMATICAL LOGIC",
                "head": "Read the math rule",
                "body": "Review a plain-English goal, a worked table, and boundary guards before touching syntax.",
            },
            {
                "num": "02",
                "step": "8 MIN (+15M SOLO RULE)",
                "head": "Decompose before coding",
                "body": "Write inputs, step transitions, and stopping conditions solo to unlock Socratic ZPD clues.",
            },
            {
                "num": "03",
                "step": "12 MIN · CODE & AUDIT",
                "head": "Run tests & audit",
                "body": "Implement Python in the VS Code editor, verify RAM tests, and audit every line as Auditor.",
            },
        ],
        "chips_eyebrow": "CONCEPTS PRACTICED ACROSS THE 5 PROTOTYPE TASKS",
        "chips_badge": "Multi-Session Suite",
        "concept_chips": [
            "Arithmetic sequences",
            "Accumulator loop",
            "range() indexing",
            "Piecewise if/elif/else",
            "= vs ==",
            "Modulo (%)",
            "while loop invariant",
            "Tuple swap (a, b)",
            "// vs / division",
            "Distinct pairs (i < j)",
            "Guard clauses",
            "Vacuous truth",
        ],
        "rail_guide": "Guide",
        "home_btn": "⌂ Home",
        "rail_task": "Choose 1 task (25–30 min)",
        "rail_workflow": "Think–Pair–GenAI–Audit–Reflect Workflow",
        "rail_mode": "Mode & RAM",
        "rail_cards": "Bridge Cards",
        "stage_labels": {
            "Think": "Think",
            "Pair": "Pair",
            "GenAI Support": "GenAI Support",
            "Audit": "Audit",
            "Reflect": "Reflect",
        },
        "view_student": "Student",
        "view_instructor": "Instructor",
        "reset_btn": "Reset",
        "reset_help": "Clear all RAM session state",
        "kc_btn": "📚 Knowledge Cards",
        "kc_header": "Mapped to {short_title} (`{filename}`)",
        "kc_caption": (
            "Active Task Cards ({short_tag}) · Click Insert minimal example to append a snippet into "
            "`{filename}` without resetting your code."
        ),
        "kc_active_tag": "Active Task",
        "kc_math_label": "Math Notation",
        "kc_py_label": "Python Equivalent",
        "kc_insert_btn": "Insert minimal example into {filename}",
        "kc_other_expander": "Reference Cards from Other Prototype Tasks (Read-Only)",
        "single_session_tag": "~25–30 min single session",
        "your_goal": "Your Goal:",
        "concrete_example": "Concrete Everyday Example",
        "step_rule_label": "Plain-English Step Rule:",
        "watch_out_label": "Watch out for:",
        "formal_spec_exp": "Formal Mathematical Specification (Optional)",
        "four_stages_cap": "Four Task Stages: Mathematical Logic → Algorithmic Decomposition → Python Implementation → GenAI Reflection.",
        "srl_exp": "📜 SRL Contract (15-Min Solo Rule) & Trio Partnership",
        "srl_text_1": (
            "**SRL Contract:** Complete 15 minutes of independent solo Think reasoning before requesting GenAI "
            "assistance (within your ~25–30 min single-task session). Submitting unmarked AI-generated code incurs a "
            "**20% penalty**."
        ),
        "srl_text_2": (
            "**Trio Partnership Logic Bridge:** Students act as Active Co-creators (study logs, manual code "
            "improvement, auditing AI output), Teachers act as Learning Designers & Ethical Mentors, and GenAI "
            "Tools act as Socratic Cognitive Scaffolds within the Zone of Proximal Development (ZPD)."
        ),
        "timer_btn": "Start / Check 15-Min Solo Think Timer (RAM)",
        "timer_active": "Solo Think timer active in RAM: **{mins:02d}:{secs:02d}** remaining.",
        "structured_plan_title": "Structured Solo Plan for `{fn_name}` (Unlocks GenAI Support)",
        "plan_q1": "1. Inputs (names & types):",
        "plan_q2": "2. State update per step:",
        "plan_q3": "3. Stopping condition:",
        "srl_checkbox": "SRL Contract: I reasoned solo first (15-min solo rule) and will audit every AI clue before trusting it.",
        "submit_plan_btn": "Submit Initial Plan & Unlock GenAI Support →",
        "submit_plan_warn": "Enter at least one structured line (Inputs, State update, or Stopping condition) first.",
        "pair_title": "Pair Comparison · {short_title} (`{fn_name}`)",
        "pair_locked": "Instructor Demo Toggle: Pair stage is currently locked for whole-class discussion.",
        "pair_your_head": "Your Plan for {short_title} (Volatile RAM Only)",
        "pair_not_entered": "(Not entered yet — fill in Think stage)",
        "pair_not_entered_short": "(Not entered yet)",
        "pair_in_lbl": "Inputs:",
        "pair_step_lbl": "State update per step:",
        "pair_stop_lbl": "Stopping condition:",
        "pair_peer_head": "Sample Peer Plan for {short_title} (Simulated Scaffold — not collected peer data)",
        "pair_zero_note": "Zero-Data Compliance: The peer card above is a static simulated scaffold, never real student records.",
        "to_genai_btn": "Proceed to GenAI Support →",
        "genai_title": "GenAI Support · {short_title} (`{fn_name}`)",
        "genai_locked_instr": "Instructor Demo Toggle: GenAI Support is currently locked for whole-class sync.",
        "genai_locked_srl": (
            "GenAI Support for {short_title} is locked under the SRL Contract until you submit your "
            "initial structured plan in the Think stage."
        ),
        "back_think_btn": "← Go to Think Stage to Submit Plan",
        "cat_standing_pill": "AI Agent · Standing By ({short_title})",
        "cat_title": "Orange Cat Socratic Tutor (ZPD Scaffold)",
        "cat_sub": "ChatGPT Logic Mode (5.4) & Gemini Debug Mode (3.1 Pro) · Scoped to <code>{filename}</code>.",
        "open_cat_btn": "🐱 Open Cat Agent",
        "three_gaps_exp": "🌉 How Trio Roles Bridge the Three Gaps",
        "three_gaps_body": (
            "**Teaching–Learning Gap:** GenAI tools supply timely ZPD hints while teachers design structured "
            "scaffolds. **Pedagogical–Technology Gap:** Students co-design learning logs and audit whether AI "
            "suggestions match course pedagogy. **Learning–Technology Gap:** Teachers and peers structure "
            "boundary testing so GenAI supports rather than replaces human thought."
        ),
        "studio_guard_pill": "◎ socratic guard on",
        "studio_new_btn": "+ new session",
        "studio_session_pill": "New session · {count} msg",
        "studio_clear_help": "Clear session messages in RAM",
        "studio_close_help": "Collapse to standing Orange Cat",
        "studio_modes": [
            "ChatGPT Logic Mode (5.4)",
            "Gemini Debug Mode (3.1 Pro)",
            "Auditor Third-Eye Mode",
        ],
        "studio_welcome": (
            "Ask about mathematics or Python for <b>{short_title}</b> "
            "(<code>{fn_name}</code>). The tutor reads your active mission, "
            "your Think and Pair notes, and your live editor buffer — and guides rather than handing over the answer."
        ),
        "studio_sugs": [
            "Diagnose the logic in my current `{fn_name}` code",
            "Give me a Socratic hint for {short_title} without full code",
            "Explain boundary/edge cases in `{fn_name}`",
        ],
        "studio_thinking": "Reading your code and reasoning through a hint...",
        "studio_tutor_lbl": "LOGIC BRIDGE TUTOR · {short_title}",
        "studio_guard_tag": "socratic guard · on",
        "studio_scope_btn": "≡ how this reply was scoped",
        "studio_copy_btn": "⧉ copy",
        "studio_log_btn": "◫ Log to Audit stage",
        "studio_input_ph": "Ask a question about {fn_name}...",
        "studio_hint_left": "Enter sends · Shift + Enter for a new line",
        "studio_hint_right": "Session-only RAM · Never saved or transmitted.",
        "audit_title": "Audit · Third-Eye Verification ({short_title})",
        "audit_banner_head": "Auditor / Third-Eye Reminder",
        "audit_banner_body": (
            "As an Active Co-creator, audit every line before trusting it. Unmarked AI-generated code carries "
            "a 20% penalty under the SRL Contract."
        ),
        "audit_line_num": "Tag an edited or verified line number in `{filename}`:",
        "audit_confirm_btn": "Confirm Audit & Advance to Reflect →",
        "audit_warn": "Please check all 3 task-specific audit boxes and tag at least one verified line number first.",
        "reflect_title": "Reflect · GenAI Reflection ({short_title})",
        "reflect_think_head": "Your Initial Think Note ({short_title})",
        "reflect_no_note": "(No Think note recorded yet)",
        "reflect_status_ok": "Prototype Output Verified in RAM",
        "reflect_status_wip": "Prototype Output (In Progress)",
        "reflect_code_cap": "Current `{filename}` Structure ({status}):",
        "reflect_ram_suffix": "(RAM-only, never saved)",
        "reflect_ph": "Reflect on {fn_name} ({rule})...",
        "reflect_zero_cap": "Zero-Data Note: Reflections live strictly in volatile st.session_state and are never stored or transmitted.",
        "rubric_exp": "📊 Cyclic Refinement Framework & Local Self-Check Rubric (RAM-Only)",
        "rubric_cap": (
            "Constructs aligned with Q4 Evaluation (Computational Thinking, Programming Proficiency, Affective Outcomes, "
            "and Metacognitive Monitoring; AIERS/AIMS serve as conceptual/planned lenses only, with zero data stored)."
        ),
        "gov_exp": "📋 Project Governance, Three Gaps & Sustainability (Team 2635)",
        "gov_p1": (
            "**Prototype vs. Validated Scope:** The broader instructional toolkit roadmap spans 20 GenAI-powered "
            "bridge tasks and 50 prompt templates (Prototype repository scope, not all validated yet). Five Prototype "
            "tasks are active here across multiple ~25–30 minute sessions, and Prototype Outputs in this RAM sandbox "
            "are explicitly distinguished from Validated Outputs verified against curriculum rubrics."
        ),
        "gov_p2": (
            "**Pilot Context, Timeline & Design Targets:** Designed for introductory Python courses within the MIT / "
            "AI and Educational Technology context, Phase 1 (Mar–Aug 2026) focuses on toolkit preparation and "
            "curriculum consultation, and Phase 2 (Sep–Dec 2026) focuses on classroom execution. Because no ethics "
            "approval for participant data collection exists, zero participant counts or empirical gains are claimed; "
            "any problem-solving improvement target (such as a 30% modularization gain) is framed strictly as an "
            "ambitious design goal to be validated later with clear rubrics."
        ),
        "gov_p3": (
            "**Trio Roles, Three Editorial Gaps & Structural Sustainability:** Students act as Active Co-creators "
            "(study logs, manual code improvement, auditing AI output), Teachers act as Learning Designers & Ethical "
            "Mentors (guiding co-design, mentoring pedagogical design, ensuring toolkit quality and curricular "
            "alignment, and enforcing academic integrity limits), and GenAI tools (ChatGPT Logic Mode 5.4 and Gemini "
            "Debug Mode 3.1 Pro) operate as Socratic ZPD scaffolds. Together they address the **teaching–learning gap** "
            "(AI ZPD hints + teacher scaffolds), the **pedagogical–technology gap** (students co-designing logs and "
            "auditing AI fit), and the **learning–technology gap** (teachers and peers scaffolding boundary testing). "
            "Departmental teaching teams maintain Trio materials, institutional/lightweight API quotas sustain "
            "recurring usage, and workshops share reusable templates across STEM departments."
        ),
        "instr_title": "Simulated Classroom Demo · {short_title}",
        "instr_cap": (
            "Illustrative whole-class orchestration view using static simulated counts in RAM. "
            "Zero student IDs, telemetry, or live records exist."
        ),
        "instr_dist_head": "Simulated Stage Distribution (Static Demo Counts)",
        "instr_pace_head": "Whole-Class Pacing Controls (RAM-Only Session Toggles)",
        "instr_lock_pair": "Lock Pair Stage",
        "instr_lock_pair_help": "Demonstrates instructor pacing control in st.session_state only.",
        "instr_lock_genai": "Lock GenAI Support",
        "instr_lock_genai_help": "Demonstrates holding GenAI Support until the 15-minute solo Think phase finishes.",
        "instr_bn_head": "Active Task Simulated Bottleneck (`{filename}`)",
        "instr_proj_btn": "Project to screen",
        "instr_cross_exp": "🗂️ Cross-Task Simulated Bottleneck Illustrations (Other Tasks)",
        "instr_cross_cap": "Explicitly labelled cross-task illustrations from other Prototype tasks:",
        "instr_rubric_exp": "📊 Cyclic Refinement Rubric & Structural Sustainability",
        "instr_teacher_note": (
            "**Teachers as Learning Designers & Ethical Mentors:** Staff guide co-design, mentor pedagogical design, "
            "ensure toolkit quality and curriculum alignment, and sustain Trio materials across STEM workshops."
        ),
        "dialog_title": "Project to Screen · Simulated Bottleneck Comparison",
        "dialog_cap": "Simulated Classroom Demo ({short_title} · {filename}) · No Live Student Data Collected",
        "dialog_math": "Mathematical Rule",
        "dialog_buggy": "Buggy Python Pattern",
        "dialog_prompt_lbl": "Class Discussion Prompt:",
        "vscode_run_label": "Run Python File (RAM Only) →",
        "vscode_run_help": "Run {filename} (RAM Only)",
        "vscode_reset_help": "Reset {filename} starter code in RAM",
        "term_ready": "Ready ({short_title}): <code>{pub_sig}</code> · Click ▶ in toolbar to run",
        "term_trace_lbl": "Variable / Call Trace (RAM):",
        "dock_note": "Zero-Data Sandbox · Session RAM Only · {short_title}",
        "col_scope": "Scope",
        "col_input": "Input",
        "col_expected": "Expected",
        "col_actual": "Actual",
        "col_result": "Result",
        "scope_example": "Example",
        "scope_edge": "Boundary Edge",
        "res_pass": "Pass",
        "res_fail": "Fail",
    },
    "zh": {
        "lang_label": "語言 / Language",
        "project_title": (
            "生成式人工智能賦能香港數學與資訊科技學系本科生從數學思維向編程實踐過渡"
        ),
        "ethics_banner": (
            "線下先導探索已完成 · 暫無參與者數據收集倫理審批 · 純記憶體（RAM）運行 · 零數據收集"
        ),
        "ethics_pill": "第 2635 組 · 原型路線圖（20 個過渡任務 / 50 個提示詞模板）",
        "proto_badge": "原型輸出 · 純記憶體（RAM）沙盒",
        "hero_eyebrow": "核心體驗 · 免登入 · 純記憶體（RAM）運行",
        "hero_headline": "將嚴謹的數學邏輯轉化為可運行的 Python 程式——告別認知超載。",
        "hero_one_liner": (
            "透過 <b>1 個橋樑過渡任務</b>（約 25–30 分鐘）跨越<b>「邏輯與語法鴻溝」</b>：先進行 15 分鐘獨立思考"
            "（自主學習契約 SRL Contract），再於 VS Code 沙盒實測 Python 程式，並以主動共創者身份審核每條蘇格拉底式 AI 線索。"
        ),
        "hero_pills": [
            "1 · 15 分鐘獨立思考拆解",
            "2 · 純記憶體編碼與追蹤",
            "3 · 第三隻眼審核與反思",
            "5 個原型任務（跨課節練習）",
        ],
        "start_cta": "🚀 開始過渡練習（任務 1）→",
        "how_eyebrow": "單節學習流程",
        "how_title": "單一過渡任務，約 25–30 分鐘，三個核心步驟。",
        "how_sub": (
            "建議先從<b>任務 1</b> 開始。本原型系統提供 5 個過渡任務供多節課練習"
            "（屬於 20 個任務與 50 個提示詞模板原型路線圖，尚未全部完成實證驗證）。"
        ),
        "moves": [
            {
                "num": "01",
                "step": "5 分鐘 · 數學邏輯梳理",
                "head": "先讀懂數學規則",
                "body": "在接觸語法前，先透過白話目標、生活實例表與邊界條件掌握運算規律。",
            },
            {
                "num": "02",
                "step": "8 分鐘（含 15 分鐘獨立規則）",
                "head": "先拆解演算法再寫程式",
                "body": "獨立寫出輸入參數、單步狀態更新與終止條件，即可解鎖最近發展區（ZPD）蘇格拉底提示。",
            },
            {
                "num": "03",
                "step": "12 分鐘 · 編碼與審核",
                "head": "運行測試並逐行審核",
                "body": "在 VS Code 編輯器編寫 Python，驗證純記憶體測試案例，並以審核員（Auditor）視角把關。",
            },
        ],
        "chips_eyebrow": "5 個原型任務涵蓋的核心計算思維概念",
        "chips_badge": "跨課節練習套件",
        "concept_chips": [
            "等差數列求和",
            "累加器迴圈（Accumulator）",
            "range() 零基索引",
            "分段函數 if/elif/else",
            "賦值 = 與比較 ==",
            "取餘運算（%）",
            "while 迴圈不變量",
            "元組同步交換（a, b）",
            "整除 // 與浮點除 /",
            "無序組合對（i < j）",
            "邊界防護語句（Guard）",
            "空集真值（Vacuous Truth）",
        ],
        "rail_guide": "導覽",
        "home_btn": "⌂ 返回首頁",
        "rail_task": "選擇 1 個任務（25–30 分鐘）",
        "rail_workflow": "思考－配對－GenAI 支援－審核－反思 五階段工作流",
        "rail_mode": "視角與記憶體",
        "rail_cards": "知識橋樑卡",
        "stage_labels": {
            "Think": "思考 Think",
            "Pair": "配對 Pair",
            "GenAI Support": "GenAI 支援",
            "Audit": "審核 Audit",
            "Reflect": "反思 Reflect",
        },
        "view_student": "學生視角",
        "view_instructor": "教師視角",
        "reset_btn": "重設",
        "reset_help": "清除目前瀏覽器記憶體（RAM）中的所有暫存狀態",
        "kc_btn": "📚 知識橋樑卡",
        "kc_header": "對應目前任務：{short_title}（`{filename}`）",
        "kc_caption": (
            "目前任務專屬卡片（{short_tag}）· 點擊「插入精簡範例」可將對應程式碼片段附加至 "
            "`{filename}`，不會覆蓋你已寫的內容。"
        ),
        "kc_active_tag": "目前任務專屬",
        "kc_math_label": "數學符號表達",
        "kc_py_label": "Python 程式對應",
        "kc_insert_btn": "插入精簡範例至 {filename}",
        "kc_other_expander": "其他原型任務參考卡片（唯讀對照）",
        "single_session_tag": "單節約 25–30 分鐘",
        "your_goal": "任務目標：",
        "concrete_example": "生活化具體實例",
        "step_rule_label": "白話步驟規則：",
        "watch_out_label": "常見陷阱提醒：",
        "formal_spec_exp": "形式化數學規格（選讀展開）",
        "four_stages_cap": "任務四階段遞進：數學邏輯（Mathematical Logic）→ 演算法拆解（Algorithmic Decomposition）→ Python 實作 → GenAI 反思。",
        "srl_exp": "📜 自主學習契約（15 分鐘獨立思考規則）與三元協作夥伴關係",
        "srl_text_1": (
            "**自主學習契約（SRL Contract）：** 在向 GenAI 請求輔助前，須先完成 15 分鐘獨立思考與邏輯拆解"
            "（納入單節 25–30 分鐘任務流程）。若提交未經標註的 AI 生成程式碼，將扣減 **20% 分數**。"
        ),
        "srl_text_2": (
            "**學生—教師—GenAI 三元協作邏輯橋樑（Trio Partnership）：** 學生擔任「主動共創者」（撰寫學習日誌、手動優化程式碼、審核 AI 輸出）；"
            "教師擔任「學習設計師與倫理導師」；GenAI 工具則作為最近發展區（ZPD）內的蘇格拉底式認知鷹架，輔助而非取代人類思考。"
        ),
        "timer_btn": "啟動 / 檢視 15 分鐘獨立思考計時器（RAM）",
        "timer_active": "記憶體獨立計時器運行中：尚餘 **{mins:02d}:{secs:02d}**。",
        "structured_plan_title": "為 `{fn_name}` 擬定結構化獨立方案（提交後解鎖 GenAI 支援）",
        "plan_q1": "1. 輸入參數（變數名稱與型別）：",
        "plan_q2": "2. 單步狀態更新規則：",
        "plan_q3": "3. 迴圈或分支終止條件：",
        "srl_checkbox": "自主學習契約承諾：我已完成獨立思考（15 分鐘規則），並會親自審核每條 AI 線索。",
        "submit_plan_btn": "提交初始方案並解鎖 GenAI 支援 →",
        "submit_plan_warn": "請先填寫至少一項結構化規劃（輸入參數、單步狀態更新或終止條件）。",
        "pair_title": "同儕方案對照 · {short_title}（`{fn_name}`）",
        "pair_locked": "教師演示控制：目前「配對 Pair」階段已暫時鎖定，供全班集中討論。",
        "pair_your_head": "你的 {short_title} 規劃方案（僅存於暫存記憶體 RAM）",
        "pair_not_entered": "（尚未填寫——請先於「思考 Think」階段輸入）",
        "pair_not_entered_short": "（尚未填寫）",
        "pair_in_lbl": "輸入參數：",
        "pair_step_lbl": "單步狀態更新：",
        "pair_stop_lbl": "終止條件：",
        "pair_peer_head": "{short_title} 模擬同儕方案（靜態教學鷹架——非真實學生數據）",
        "pair_zero_note": "零數據倫理聲明：上方同儕卡片為預設教學示範文本，絕不收集或儲存真實學生紀錄。",
        "to_genai_btn": "前往 GenAI 支援階段 →",
        "genai_title": "GenAI 認知鷹架支援 · {short_title}（`{fn_name}`）",
        "genai_locked_instr": "教師演示控制：目前「GenAI 支援」階段已暫時鎖定，供課堂同步講解。",
        "genai_locked_srl": (
            "依據自主學習契約（SRL Contract），{short_title} 的 GenAI 支援目前處於鎖定狀態；請先在「思考 Think」階段提交你的結構化規劃。"
        ),
        "back_think_btn": "← 返回思考階段提交規劃",
        "cat_standing_pill": "AI 認知夥伴 · 待命中（{short_title}）",
        "cat_title": "橘貓蘇格拉底導師（ZPD 認知鷹架）",
        "cat_sub": "ChatGPT 邏輯模式（5.4）與 Gemini 除錯模式（3.1 Pro）· 僅針對 <code>{filename}</code> 提供啟發。",
        "open_cat_btn": "🐱 喚醒橘貓 AI 導師",
        "three_gaps_exp": "🌉 三元夥伴如何彌合「三重鴻溝」（回應編委會建議）",
        "three_gaps_body": (
            "**教與學鴻溝（Teaching–Learning Gap）：** GenAI 提供即時 ZPD 線索，教師設計結構化過渡任務鷹架。"
            "**教學法與技術鴻溝（Pedagogical–Technology Gap）：** 學生透過學習日誌與審核紀錄，檢視 AI 建議是否契合課程教學目標。"
            "**學習與技術鴻溝（Learning–Technology Gap）：** 教師與同儕引導邊界測試與反例驗證，確保 AI 輔助而非替代獨立思考。"
        ),
        "studio_guard_pill": "◎ 蘇格拉底防劇透已開啟",
        "studio_new_btn": "+ 開啟新對話",
        "studio_session_pill": "本次對話 · {count} 則訊息",
        "studio_clear_help": "清除記憶體中的對話訊息",
        "studio_close_help": "收合為待命橘貓卡片",
        "studio_modes": [
            "ChatGPT 邏輯模式 (5.4)",
            "Gemini 除錯模式 (3.1 Pro)",
            "審核員第三隻眼模式 (Auditor)",
        ],
        "studio_welcome": (
            "歡迎針對 <b>{short_title}</b>（<code>{fn_name}</code>）提問數學邏輯或 Python 語法。"
            "導師會讀取目前任務規格、你的思考/配對筆記與編輯器即時程式碼——只提供啟發性線索，絕不直接給出完整答案。"
        ),
        "studio_sugs": [
            "診斷我目前 `{fn_name}` 程式碼的邏輯問題",
            "給我一個 {short_title} 的蘇格拉底提示（不要直接給完整程式碼）",
            "解釋 `{fn_name}` 容易出錯的邊界與極端情況",
        ],
        "studio_thinking": "正在閱讀你的程式碼並推演啟發線索...",
        "studio_tutor_lbl": "邏輯橋樑導師 · {short_title}",
        "studio_guard_tag": "蘇格拉底防護 · 開啟",
        "studio_scope_btn": "≡ 檢視本回覆的上下文範圍",
        "studio_copy_btn": "⧉ 複製內容",
        "studio_log_btn": "◫ 記錄至審核階段",
        "studio_input_ph": "輸入關於 {fn_name} 的問題...",
        "studio_hint_left": "按 Enter 發送 · Shift + Enter 換行",
        "studio_hint_right": "僅存於瀏覽器記憶體（RAM）· 絕不上傳或儲存。",
        "audit_title": "審核 Audit · 第三隻眼獨立驗證（{short_title}）",
        "audit_banner_head": "審核員（Auditor）/ 第三隻眼提醒",
        "audit_banner_body": (
            "作為主動共創者，採納任何程式碼前必須逐行審核。依據自主學習契約，未標註的 AI 生成程式碼將被扣減 20% 分數。"
        ),
        "audit_line_num": "標記你在 `{filename}` 中已修改或親自驗證的行號：",
        "audit_confirm_btn": "確認審核無誤並進入反思階段 →",
        "audit_warn": "請先勾選全部 3 項任務專屬審核項目，並標記至少 1 個已驗證行號。",
        "reflect_title": "反思 Reflect · GenAI 學習遷移總結（{short_title}）",
        "reflect_think_head": "你最初的思考筆記（{short_title}）",
        "reflect_no_note": "（尚未填寫思考筆記）",
        "reflect_status_ok": "原型輸出已於 RAM 通過驗證",
        "reflect_status_wip": "原型輸出（編寫中）",
        "reflect_code_cap": "目前 `{filename}` 程式結構（{status}）：",
        "reflect_ram_suffix": "（僅存於記憶體 RAM，絕不留存）",
        "reflect_ph": "記錄你在 {fn_name}（{rule}）中的思維轉換體會...",
        "reflect_zero_cap": "零數據聲明：反思內容僅暫存於瀏覽器 st.session_state，關閉頁面即自動銷毀。",
        "rubric_exp": "📊 循環改進評估框架與本地自檢量規（純記憶體版）",
        "rubric_cap": (
            "對應計劃書 Q4 評估維度（計算思維、編程熟練度、情感態度與元認知監控；AIERS/AIMS 僅作為概念與未來研究量表參考，本系統不收集任何數據）。"
        ),
        "gov_exp": "📋 項目治理、三重鴻溝與可持續發展說明（第 2635 組）",
        "gov_p1": (
            "**原型產出與實證驗證界線：** 完整教學工具包路線圖規劃為 20 個 GenAI 過渡任務與 50 個提示詞模板（屬原型開發範疇，尚未全部驗證）。"
            "本系統目前開放 5 個原型任務供多節課練習，且明確區分「原型輸出（Prototype Output）」與經課程量規驗證的「實證輸出（Validated Output）」。"
        ),
        "gov_p2": (
            "**先導情境、時間表與設計目標：** 本系統面向香港 MIT 學系「Python 程式設計導論」及「人工智能與教育科技」相關課程情境。"
            "第一階段（2026 年 3 月至 8 月）進行工具包研發與課程對接；第二階段（2026 年 9 月至 12 月）開展課堂試點與評估。"
            "鑑於目前尚無參與者數據收集倫理審批，本系統不虛構任何學生人數或實證學習增益；計劃書中提及的「解決複雜問題能力提升 30%」僅作為未來需透過明確量規驗證的進取型設計目標。"
        ),
        "gov_p3": (
            "**三元角色分工、三重鴻溝與結構可持續性：** 學生擔任主動共創者（撰寫學習日誌、手動改進程式碼、審核 AI 輸出）；"
            "教師擔任學習設計師與倫理導師（指導共創設計、輔導教學法設計、把關工具包品質與課程契合度，並規範學術誠信邊界）；"
            "GenAI 工具（ChatGPT 邏輯模式 5.4 與 Gemini 除錯模式 3.1 Pro）擔任 ZPD 蘇格拉底認知鷹架。"
            "三方協同彌合「教與學鴻溝」、「教學法與技術鴻溝」及「學習與技術鴻溝」。項目結束後由學系教學團隊維護三元教材，結合校內與輕量化 API 配額控制成本，並透過工作坊向其他 STEM 學系推廣。"
        ),
        "instr_title": "課堂協同模擬演示 · {short_title}",
        "instr_cap": (
            "此為使用靜態模擬人數的全班教學編排示範視角，系統內不存在任何真實學生學號、遙測日誌或即時監控數據。"
        ),
        "instr_dist_head": "模擬課堂階段分佈（靜態示範人數）",
        "instr_pace_head": "全班節奏演示控制（僅影響目前瀏覽器狀態）",
        "instr_lock_pair": "鎖定「配對」階段",
        "instr_lock_pair_help": "示範教師如何在全班集中討論時暫停配對階段（僅作用於本地 session_state）。",
        "instr_lock_genai": "鎖定「GenAI 支援」階段",
        "instr_lock_genai_help": "示範教師如何在 15 分鐘獨立思考完成前統一管控 AI 輔助開放時機。",
        "instr_bn_head": "目前任務常見認知瓶頸模擬（`{filename}`）",
        "instr_proj_btn": "投屏對比講解",
        "instr_cross_exp": "🗂️ 其他原型任務跨任務瓶頸示範（明確標註）",
        "instr_cross_cap": "以下為明確標註的跨任務教學示範案例（來自其他原型任務）：",
        "instr_rubric_exp": "📊 循環改進評估量規與結構可持續性",
        "instr_teacher_note": (
            "**教師作為學習設計師與倫理導師：** 教師負責引導學生共創、提供教學法指導、確保工具包與課程大綱對齊，並透過跨學系工作坊延續成果。"
        ),
        "dialog_title": "課堂投屏 · 常見邏輯與語法瓶頸對比",
        "dialog_cap": "模擬課堂示範（{short_title} · {filename}）· 零真實學生數據",
        "dialog_math": "數學邏輯規則",
        "dialog_buggy": "典型錯誤 Python 寫法",
        "dialog_prompt_lbl": "課堂引導提問：",
        "vscode_run_label": "Run Python File (RAM Only) →",
        "vscode_run_help": "在記憶體沙盒中運行 {filename}",
        "vscode_reset_help": "重設 {filename} 初始範本",
        "term_ready": "就緒（{short_title}）：<code>{pub_sig}</code> · 點擊右上角 ▶ 按鈕運行",
        "term_trace_lbl": "變數與函數呼叫追蹤（RAM）：",
        "dock_note": "零數據安全沙盒 · 僅限目前記憶體 · {short_title}",
        "col_scope": "測試類型",
        "col_input": "輸入參數",
        "col_expected": "預期輸出",
        "col_actual": "實際輸出",
        "col_result": "結果",
        "scope_example": "公開範例",
        "scope_edge": "邊界極端測試",
        "res_pass": "通過",
        "res_fail": "未通過",
    },
}


def get_lang() -> str:
    return st.session_state.get("lang", "en")


def tr(key: str, **kwargs: Any) -> Any:
    lang = get_lang()
    val = I18N.get(lang, I18N["en"]).get(key, I18N["en"].get(key, key))
    if isinstance(val, str) and kwargs:
        return val.format(**kwargs)
    return val


# =========================================================
# LOCKED PROJECT TERMS, ETHICS & PEDAGOGICAL CONSTANTS
# =========================================================
WORKFLOW_STAGES = [
    "Think",
    "Pair",
    "GenAI Support",
    "Audit",
    "Reflect",
]

TRIO_ROLES = {
    "Algorithm Designer": {
        "label_en": "Algorithm Designer",
        "label_zh": "演算法設計師 (Algorithm Designer)",
        "focus_en": "Defines Mathematical Logic & Algorithmic Decomposition before syntax is written.",
        "focus_zh": "在撰寫語法前，負責梳理數學邏輯與演算法步驟拆解。",
    },
    "Coder": {
        "label_en": "Coder",
        "label_zh": "程式實作員 (Coder)",
        "focus_en": "Implements decomposed steps in Python and monitors variable traces in the RAM sandbox.",
        "focus_zh": "將拆解步驟轉化為 Python 程式碼，並在記憶體沙盒中追蹤變數狀態。",
    },
    "Auditor": {
        "label_en": "Auditor",
        "label_zh": "品質審核員 (Auditor)",
        "focus_en": "Leads GenAI Reflection and audits AI clues and boundary counterexamples.",
        "focus_zh": "擔任「第三隻眼」，獨立驗證邊界反例並審核每條 AI 啟發線索。",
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
# SINGLE SOURCE OF TRUTH: BILINGUAL TASK_CONFIG REGISTRY (5 PROTOTYPE TASKS)
# =========================================================
TASK_ORDER: List[str] = [
    "deposit_sequence_loop",
    "tiered_fare_piecewise",
    "candies_euclidean_gcd",
    "probability_counting_pairs",
    "logic_truth_counterexamples",
]

TASK_CONFIG: Dict[str, Dict[str, Any]] = {
    "deposit_sequence_loop": {
        "id": "deposit_sequence_loop",
        "filename": "total_deposits.py",
        "function_name": "total_deposits",
        "status": "Prototype",
        "formal_latex": r"d_k = a_0 + (k - 1)\Delta, \quad S_n = \sum_{k=1}^{n} d_k = \sum_{w=0}^{n-1} (a_0 + w\Delta)",
        "starter_code": """def total_deposits(start, step, weeks):
    # Stage: Mathematical Logic -> Algorithmic Decomposition -> Python Implementation
    # Example: total_deposits(10, 5, 3) -> 10 + 15 + 20 = 45
    total = 0
    # TODO: Loop w over range(weeks) and accumulate start + w * step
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
        "en": {
            "short_title": "Task 1 · Deposit Loop",
            "short_tag": "SEQUENCES & ACCUMULATION",
            "title": "Bridge Task 1: Arithmetic Sequences & Deposit Loop",
            "pedagogy": "SBL · Sequences & Accumulation",
            "goal": (
                "You deposit `start` dollars in Week 1, and each subsequent week you add `step` more dollars than "
                "the week before. Return the total savings after `weeks` weeks."
            ),
            "example_table": [
                {"Week": "Week 1 (w = 0)", "Deposit": "10 + 0 * 5 = 10", "Running Total": "10"},
                {"Week": "Week 2 (w = 1)", "Deposit": "10 + 1 * 5 = 15", "Running Total": "25"},
                {"Week": "Week 3 (w = 2)", "Deposit": "10 + 2 * 5 = 20", "Running Total": "45"},
            ],
            "simple_rule": "For w in range(weeks): add (start + w * step) to total  |  Return total",
            "watch_out": "Week 1 adds start + 0 * step (not 1 * step), and weeks == 0 must return 0.",
            "think_placeholders": {
                "inputs": "e.g., start (int), step (int), weeks (int >= 0)",
                "step": "e.g., Loop w in range(weeks) and add start + w * step to total",
                "stop": "e.g., Stop after weeks iterations and return total (0 when weeks == 0)",
            },
            "simulated_peer": {
                "inputs": "start (int), step (int), weeks (int >= 0)",
                "state_update": "Loop w from 1 to weeks and add start + w * step to total",
                "stopping_condition": "Stop after weeks steps and return total",
                "tags": ["Off-by-one boundary (w=1..weeks vs 0..weeks-1)", "Zero-indexed range() shift"],
            },
            "genai_context": {
                "hints": [
                    "In Python, `range(weeks)` begins at `w = 0`, which represents Week 1 (`start + 0 * step`).",
                    "Accumulate `total += start + w * step` inside `for w in range(weeks):`.",
                    "Verify `weeks == 0`: `range(0)` executes zero times so `total` stays `0`.",
                ],
                "edge_focus": "when `weeks == 0` (empty sequence) or `weeks == 1` (single initial deposit `start`)",
                "checkin_question": (
                    "If you trace `total_deposits(10, 5, 3)` by hand with `w = 0, 1, 2`, what is added on `w = 0`?"
                ),
            },
            "audit_hints": {
                "check_1": "Zero-based indexing checked (`w = 0` maps to Week 1: `start + 0 * step`)",
                "check_2": "Loop boundary tested (`range(weeks)` runs `weeks` times and returns `0` when `weeks == 0`)",
                "check_3": "No unverified AI lines kept (accumulator `total` updated manually and audited)",
                "line_tip": "Verify the `for w in range(weeks):` and `total += ...` lines in `total_deposits.py`.",
            },
            "reflect_prompt": (
                "Which sequence indexing habit (1-based Week k in math vs. 0-based `range(weeks)` in Python) behaved differently?"
            ),
            "knowledge_cards": [
                {
                    "id": "t1_seq_sum",
                    "title": "Arithmetic Sequence Summation",
                    "latex": r"S_n = \sum_{k=1}^{n} \bigl(a_0 + (k - 1)\Delta\bigr) = \sum_{w=0}^{n-1} (a_0 + w\Delta)",
                    "python": "total = 0\nfor w in range(weeks):\n    total += start + w * step",
                    "snippet": "\n# Task 1 helper: zero-indexed sequence accumulation\nfor w in range(weeks):\n    total += start + w * step\n",
                },
                {
                    "id": "t1_accumulator",
                    "title": "Accumulator Loop Pattern",
                    "latex": r"\text{total}_{w+1} = \text{total}_w + d_{w+1}, \quad \text{total}_0 = 0",
                    "python": "total = 0  # identity element for addition\n# update total inside loop, return after loop",
                    "snippet": "\n# Task 1 helper: initialize accumulator before loop\ntotal = 0\n",
                },
                {
                    "id": "t1_off_by_one",
                    "title": "Zero-Based range() & Off-by-One Boundary",
                    "latex": r"\text{range}(n) = \{0, 1, \dots, n - 1\} \quad (|\text{range}(n)| = n)",
                    "python": "# w = 0 is Week 1 -> start + 0 * step\n# weeks = 0 -> range(0) runs 0 times -> returns 0",
                    "snippet": "\n# Task 1 boundary check: range(weeks) handles weeks == 0\nif weeks <= 0:\n    return 0\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task1_off_by_one",
                "badge": "SIMULATED · TASK 1 SEQUENCE LOOP",
                "title": "Demo (Task 1): 11 simulated students off by 1 in range()",
                "summary": (
                    "Students started Week 1 with `start + 1 * step` instead of `start + 0 * step`, inflating "
                    "`total_deposits(10, 5, 3)` from `45` to `60`."
                ),
                "math_rule": r"d_1 = a_0 + 0 \cdot \Delta, \quad d_k = a_0 + (k - 1)\Delta",
                "buggy_code": """def total_deposits(start, step, weeks):
    total = 0
    for w in range(1, weeks + 1):
        # Bug: adds w * step on Week 1 instead of (w - 1) * step
        total += start + w * step
    return total""",
                "discussion_prompt": "Ask the Auditor role: what does this buggy loop return for `total_deposits(15, 10, 1)`?",
            },
        },
        "zh": {
            "short_title": "任務 1 · 等差儲蓄累加",
            "short_tag": "數列與累加器",
            "title": "過渡任務 1：等差數列求和與儲蓄累加迴圈",
            "pedagogy": "情境式學習（SBL）· 數列與累加",
            "goal": (
                "第 1 週存入 `start` 元，之後每週比前一週多存 `step` 元。請計算並返回連續儲蓄 `weeks` 週後的總金額。"
            ),
            "example_table": [
                {"週次": "第 1 週（w = 0）", "當週存款": "10 + 0 * 5 = 10", "累計總額": "10"},
                {"週次": "第 2 週（w = 1）", "當週存款": "10 + 1 * 5 = 15", "累計總額": "25"},
                {"週次": "第 3 週（w = 2）", "當週存款": "10 + 2 * 5 = 20", "累計總額": "45"},
            ],
            "simple_rule": "對 w in range(weeks) 循環：將 (start + w * step) 累加至 total  |  最後返回 total",
            "watch_out": "第 1 週應加 start + 0 * step（而非 1 * step），且當 weeks == 0 時必須返回 0。",
            "think_placeholders": {
                "inputs": "例如：start（整數）、step（整數）、weeks（非負整數）",
                "step": "例如：讓 w 遍歷 range(weeks)，每次將 start + w * step 累加到 total",
                "stop": "例如：執行 weeks 次迭代後結束迴圈，並返回 total（weeks == 0 時為 0）",
            },
            "simulated_peer": {
                "inputs": "start（整數）、step（整數）、weeks（非負整數）",
                "state_update": "讓 w 從 1 跑到 weeks，每次將 start + w * step 加進 total",
                "stopping_condition": "執行 weeks 步後停止並返回 total",
                "tags": ["差一錯誤（w=1..weeks 與 0..weeks-1 混淆）", "range() 零基索引偏移"],
            },
            "genai_context": {
                "hints": [
                    "在 Python 中，`range(weeks)` 從 `w = 0` 開始，正正對應第 1 週的 `start + 0 * step`。",
                    "在 `for w in range(weeks):` 迴圈內執行 `total += start + w * step`。",
                    "檢查邊界 `weeks == 0`：`range(0)` 執行零次，因此 `total` 會安全保持為 `0`。",
                ],
                "edge_focus": "當 `weeks == 0`（空數列）或 `weeks == 1`（僅存入首週 `start`）時的邊界行為",
                "checkin_question": (
                    "若你手動追蹤 `total_deposits(10, 5, 3)`（`w = 0, 1, 2`），在 `w = 0` 這一步會累加多少？"
                ),
            },
            "audit_hints": {
                "check_1": "已核對零基索引（`w = 0` 對應第 1 週：`start + 0 * step`）",
                "check_2": "已測試迴圈邊界（`range(weeks)` 執行 `weeks` 次，且 `weeks == 0` 時返回 `0`）",
                "check_3": "未保留未經審核的 AI 程式碼（已手動核對累加器 `total` 更新邏輯）",
                "line_tip": "請重點核對 `total_deposits.py` 中的 `for w in range(weeks):` 與 `total += ...` 語句。",
            },
            "reflect_prompt": (
                "數學上的「第 k 週（1 起算）」與 Python 的「`range(weeks)`（0 起算）」在思維轉換上哪裡最容易出錯？"
            ),
            "knowledge_cards": [
                {
                    "id": "t1_seq_sum",
                    "title": "等差數列求和公式與索引對齊",
                    "latex": r"S_n = \sum_{k=1}^{n} \bigl(a_0 + (k - 1)\Delta\bigr) = \sum_{w=0}^{n-1} (a_0 + w\Delta)",
                    "python": "total = 0\nfor w in range(weeks):\n    total += start + w * step",
                    "snippet": "\n# 任務 1 參考：零基索引數列累加\nfor w in range(weeks):\n    total += start + w * step\n",
                },
                {
                    "id": "t1_accumulator",
                    "title": "累加器迴圈模式（Accumulator）",
                    "latex": r"\text{total}_{w+1} = \text{total}_w + d_{w+1}, \quad \text{total}_0 = 0",
                    "python": "total = 0  # 加法單位元素初始化\n# 在迴圈內更新 total，結束後才 return",
                    "snippet": "\n# 任務 1 參考：迴圈前初始化累加器\ntotal = 0\n",
                },
                {
                    "id": "t1_off_by_one",
                    "title": "range() 零基索引與差一邊界",
                    "latex": r"\text{range}(n) = \{0, 1, \dots, n - 1\} \quad (|\text{range}(n)| = n)",
                    "python": "# w = 0 即為第 1 週 -> start + 0 * step\n# weeks = 0 -> range(0) 執行 0 次 -> 返回 0",
                    "snippet": "\n# 任務 1 邊界防護：處理 weeks <= 0\nif weeks <= 0:\n    return 0\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task1_off_by_one",
                "badge": "模擬課堂數據 · 任務 1 數列迴圈",
                "title": "示範（任務 1）：11 名模擬學生在 range() 索引上出現「差一錯誤」",
                "summary": (
                    "學生在第 1 週誤用 `start + 1 * step` 而非 `start + 0 * step`，導致 `total_deposits(10, 5, 3)` "
                    "從正確的 `45` 膨脹為 `60`。"
                ),
                "math_rule": r"d_1 = a_0 + 0 \cdot \Delta, \quad d_k = a_0 + (k - 1)\Delta",
                "buggy_code": """def total_deposits(start, step, weeks):
    total = 0
    for w in range(1, weeks + 1):
        # 錯誤：第 1 週誤加 w * step，應為 (w - 1) * step
        total += start + w * step
    return total""",
                "discussion_prompt": "請審核員（Auditor）分析：上述錯誤迴圈在執行 `total_deposits(15, 10, 1)` 時會返回什麼結果？",
            },
        },
    },
    "tiered_fare_piecewise": {
        "id": "tiered_fare_piecewise",
        "filename": "tiered_fare.py",
        "function_name": "tiered_fare",
        "status": "Prototype",
        "formal_latex": r"F(d) = \begin{cases} 0 & d \le 0 \\ 30 & 0 < d \le 2 \\ 30 + 8(d - 2) & d > 2 \end{cases}",
        "starter_code": """def tiered_fare(km):
    # Stage: Mathematical Logic -> Algorithmic Decomposition -> Python Implementation
    # Example: tiered_fare(5) -> 30 + 8 * (5 - 2) = 54
    # TODO: Implement piecewise branches for km <= 0, km <= 2, and km > 2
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
        "en": {
            "short_title": "Task 2 · Tiered Pricing",
            "short_tag": "PIECEWISE LOGIC",
            "title": "Bridge Task 2: Piecewise Function & Tiered Pricing",
            "pedagogy": "SBL · Piecewise Domain Boundaries",
            "goal": (
                "Compute taxi fare in HKD for `km` kilometers (`km >= 0`): `0` for `0` km, `30` flat rate for "
                "the first 2 km (`0 < km <= 2`), plus `8` per extra km above 2 km."
            ),
            "example_table": [
                {"Distance (km)": "0 km", "Piecewise Branch": "km <= 0 (zero distance)", "Fare (HKD)": "0"},
                {"Distance (km)": "2 km", "Piecewise Branch": "0 < km <= 2 (base flat bracket)", "Fare (HKD)": "30"},
                {"Distance (km)": "5 km", "Piecewise Branch": "km > 2 -> 30 + 8 * (5 - 2)", "Fare (HKD)": "54"},
            ],
            "simple_rule": "If km <= 0 -> 0  |  Elif km <= 2 -> 30  |  Else -> 30 + 8 * (km - 2)",
            "watch_out": "Only extra kilometers above 2 km (`km - 2`) are multiplied by 8, and `km == 2` must stay 30.",
            "think_placeholders": {
                "inputs": "e.g., km (int >= 0)",
                "step": "e.g., Branch on km <= 0 -> 0, km <= 2 -> 30, else 30 + 8 * (km - 2)",
                "stop": "e.g., Return the matched branch fare immediately",
            },
            "simulated_peer": {
                "inputs": "km (int >= 0)",
                "state_update": "If km < 2 return 30; else return 30 + 8 * km",
                "stopping_condition": "Return fare from conditional branch",
                "tags": ["Boundary threshold differs (km == 2)", "Marginal subtraction (km - 2) missing"],
            },
            "genai_context": {
                "hints": [
                    "Guard `if km <= 0: return 0` first so zero distance never charges the $30 flagfall.",
                    "Use `elif km <= 2: return 30` so the boundary `km == 2` stays inside the base bracket.",
                    "For `km > 2`, multiply only the excess distance `(km - 2)` by `8` and add `30`.",
                ],
                "edge_focus": "when `km == 0` (zero distance) or `km == 2` (exact bracket boundary)",
                "checkin_question": (
                    "In `tiered_fare(5)`, how many kilometers are billed at $8/km after the base 2 km flat fare?"
                ),
            },
            "audit_hints": {
                "check_1": "Inclusive threshold checked (`km <= 2` keeps `km == 2` at `30`)",
                "check_2": "Boundary cases tested (`km == 0` returns `0` and `km > 2` subtracts `2` via `km - 2`)",
                "check_3": "No unverified AI lines kept (`==` used for equality rather than assignment `=`)",
                "line_tip": "Verify the `if / elif / else` threshold comparisons and `(km - 2)` expression in `tiered_fare.py`.",
            },
            "reflect_prompt": (
                "Which piecewise logic habit (inclusive inequalities `<=` or subtracting the base domain `km - 2`) needed care in Python?"
            ),
            "knowledge_cards": [
                {
                    "id": "t2_piecewise",
                    "title": "Piecewise Functions & if / elif / else",
                    "latex": r"F(d) = \begin{cases} 0 & d \le 0 \\ 30 & 0 < d \le 2 \\ 30 + 8(d - 2) & d > 2 \end{cases}",
                    "python": "if km <= 0:\n    return 0\nelif km <= 2:\n    return 30\nelse:\n    return 30 + 8 * (km - 2)",
                    "snippet": "\n# Task 2 helper: piecewise domain branches\nif km <= 0:\n    return 0\nelif km <= 2:\n    return 30\nelse:\n    return 30 + 8 * (km - 2)\n",
                },
                {
                    "id": "t2_thresholds",
                    "title": "Boundary Thresholds & Marginal Excess",
                    "latex": r"d > 2 \implies \text{excess} = d - 2",
                    "python": "# Use <= 2 so d = 2 stays in the flat bracket\nextra_km = km - 2",
                    "snippet": "\n# Task 2 helper: marginal excess above 2 km\nextra_km = km - 2\n",
                },
                {
                    "id": "t2_eq_vs_assign",
                    "title": "Comparison Operators (= vs ==)",
                    "latex": r"d = 0 \text{ (math assertion)} \iff \texttt{km == 0} \text{ (Python test)}",
                    "python": "# '=' binds a variable; '==' tests equality\nif km == 0:\n    return 0",
                    "snippet": "\n# Task 2 guard: use '==' (not '=') inside if conditions\nif km == 0:\n    return 0\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task2_assign_eq",
                "badge": "SIMULATED · TASK 2 PIECEWISE LOGIC",
                "title": "Demo (Task 2): 8 simulated students used = instead of == or forgot (km - 2)",
                "summary": (
                    "Writing `if km = 0:` causes a SyntaxError, while `30 + 8 * km` charges $8 on the first 2 km "
                    "already covered by the $30 flat rate."
                ),
                "math_rule": r"d = 0 \implies F(d) = 0, \quad d > 2 \implies F(d) = 30 + 8(d - 2)",
                "buggy_code": """def tiered_fare(km):
    # Bug 1: '=' is assignment instead of '=='
    if km = 0:
        return 0
    # Bug 2: forgets to subtract the base 2 km
    return 30 + 8 * km""",
                "discussion_prompt": "Ask the Auditor role: why does `tiered_fare(2)` fail if `< 2` or `30 + 8 * km` is used?",
            },
        },
        "zh": {
            "short_title": "任務 2 · 分段計費邏輯",
            "short_tag": "分段函數與條件分支",
            "title": "過渡任務 2：分段函數（Piecewise）與階梯計費",
            "pedagogy": "情境式學習（SBL）· 定義域邊界劃分",
            "goal": (
                "計算行駛 `km` 公里（`km >= 0`）的港幣車資：`0` 公里收費 `0` 元；首 2 公里（`0 < km <= 2`）固定收費 `30` 元；"
                "超過 2 公里的部分每公里加收 `8` 元。"
            ),
            "example_table": [
                {"行駛距離（km）": "0 km", "分段定義域": "km <= 0（零距離防護）", "車資（HKD）": "0"},
                {"行駛距離（km）": "2 km", "分段定義域": "0 < km <= 2（起步價區間上限）", "車資（HKD）": "30"},
                {"行駛距離（km）": "5 km", "分段定義域": "km > 2 -> 30 + 8 * (5 - 2)", "車資（HKD）": "54"},
            ],
            "simple_rule": "若 km <= 0 -> 返回 0  |  否則若 km <= 2 -> 返回 30  |  否則 -> 返回 30 + 8 * (km - 2)",
            "watch_out": "僅超出首 2 公里的部分（`km - 2`）需乘以 8，且邊界值 `km == 2` 必須維持 30 元。",
            "think_placeholders": {
                "inputs": "例如：km（非負整數）",
                "step": "例如：依序判斷 km <= 0 返回 0，km <= 2 返回 30，其餘返回 30 + 8 * (km - 2)",
                "stop": "例如：命中對應定義域分支後立即返回車資",
            },
            "simulated_peer": {
                "inputs": "km（非負整數）",
                "state_update": "若 km < 2 返回 30；否則直接計算 30 + 8 * km",
                "stopping_condition": "由條件分支返回車資",
                "tags": ["邊界閾值偏差（漏掉 km == 2）", "未扣除起步 2 公里（漏寫 km - 2）"],
            },
            "genai_context": {
                "hints": [
                    "請在最上方先處理 `if km <= 0: return 0`，避免 0 公里誤收 30 元起步費。",
                    "使用 `elif km <= 2: return 30`，確保臨界點 `km == 2` 仍落在起步價區間。",
                    "當 `km > 2` 時，僅針對超出部分 `(km - 2)` 乘以 `8`，再加上起步價 `30`。",
                ],
                "edge_focus": "當 `km == 0`（零距離）或 `km == 2`（起步區間臨界點）時的條件判斷",
                "checkin_question": (
                    "在 `tiered_fare(5)` 中，扣除首 2 公里起步價後，共有多少公里需要按每公里 $8 計費？"
                ),
            },
            "audit_hints": {
                "check_1": "已核對閉區間閾值（`km <= 2` 確保 `km == 2` 維持 `30` 元）",
                "check_2": "已測試邊界案例（`km == 0` 返回 `0`，且 `km > 2` 正確減去首 2 公里 `km - 2`）",
                "check_3": "未保留未經審核的 AI 程式碼（相等比較均使用 `==` 而非賦值 `=`）",
                "line_tip": "請重點核對 `tiered_fare.py` 中的 `if / elif / else` 邊界符號與 `(km - 2)` 算式。",
            },
            "reflect_prompt": (
                "數學分段定義域中的「閉區間不等號（`<=`）」與「增量扣除（`km - 2`）」在轉寫為 Python 時有哪些關鍵細節？"
            ),
            "knowledge_cards": [
                {
                    "id": "t2_piecewise",
                    "title": "分段函數與 if / elif / else 分支",
                    "latex": r"F(d) = \begin{cases} 0 & d \le 0 \\ 30 & 0 < d \le 2 \\ 30 + 8(d - 2) & d > 2 \end{cases}",
                    "python": "if km <= 0:\n    return 0\nelif km <= 2:\n    return 30\nelse:\n    return 30 + 8 * (km - 2)",
                    "snippet": "\n# 任務 2 參考：分段定義域分支\nif km <= 0:\n    return 0\nelif km <= 2:\n    return 30\nelse:\n    return 30 + 8 * (km - 2)\n",
                },
                {
                    "id": "t2_thresholds",
                    "title": "臨界閾值與超額里程計算",
                    "latex": r"d > 2 \implies \text{excess} = d - 2",
                    "python": "# 使用 <= 2 確保 d = 2 留在起步價區間\nextra_km = km - 2",
                    "snippet": "\n# 任務 2 參考：計算超出 2 公里的里程\nextra_km = km - 2\n",
                },
                {
                    "id": "t2_eq_vs_assign",
                    "title": "比較運算子（==）與賦值（=）區別",
                    "latex": r"d = 0 \text{（數學命題）} \iff \texttt{km == 0} \text{（Python 條件判斷）}",
                    "python": "# '=' 用於變數賦值；'==' 用於判斷相等\nif km == 0:\n    return 0",
                    "snippet": "\n# 任務 2 邊界防護：if 條件內必須使用 '=='\nif km == 0:\n    return 0\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task2_assign_eq",
                "badge": "模擬課堂數據 · 任務 2 分段條件",
                "title": "示範（任務 2）：8 名模擬學生混用 = 與 == 或漏寫 (km - 2)",
                "summary": (
                    "寫出 `if km = 0:` 會直接觸發 SyntaxError；而寫成 `30 + 8 * km` 則會把已包含在起步價內的首 2 公里重複計費。"
                ),
                "math_rule": r"d = 0 \implies F(d) = 0, \quad d > 2 \implies F(d) = 30 + 8(d - 2)",
                "buggy_code": """def tiered_fare(km):
    # 錯誤 1：'=' 為賦值符號，條件判斷應使用 '=='
    if km = 0:
        return 0
    # 錯誤 2：忘記扣除首 2 公里起步里程
    return 30 + 8 * km""",
                "discussion_prompt": "請審核員（Auditor）分析：若條件寫成 `< 2` 或直接計算 `30 + 8 * km`，`tiered_fare(2)` 會出現什麼偏差？",
            },
        },
    },
    "candies_euclidean_gcd": {
        "id": "candies_euclidean_gcd",
        "filename": "share_candies.py",
        "function_name": "share_candies",
        "status": "Prototype",
        "formal_latex": r"\gcd(a, b) = \gcd(b, a \bmod b), \quad \text{invariant: } \gcd(a_t, b_t) = \gcd(a_0, b_0), \quad \gcd(a, 0) = a",
        "starter_code": """def share_candies(a, b):
    # Stage: Mathematical Logic -> Algorithmic Decomposition -> Python Implementation
    # Example: share_candies(12, 8) -> 4
    # TODO: Preserve gcd(a, b) invariant while b != 0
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
        "en": {
            "short_title": "Task 3 · Euclidean GCD",
            "short_tag": "INVARIANTS & MODULO",
            "title": "Bridge Task 3: Sharing Candies Equally (Euclidean GCD)",
            "pedagogy": "PBL · Invariants & Modulo Loop",
            "goal": (
                "You have `a` strawberry candies and `b` lemon candies. Find the largest equal gift-bag size "
                "that divides both `a` and `b` with zero remainder."
            ),
            "example_table": [
                {"Step": "Start", "a": "12", "b": "8", "Remainder (a % b)": "4"},
                {"Step": "Next", "a": "8", "b": "4", "Remainder (a % b)": "0"},
                {"Step": "Stop", "a": "4", "b": "0", "Remainder (a % b)": "Return a = 4"},
            ],
            "simple_rule": "While b != 0: update (a, b) = (b, a % b)  |  Return a",
            "watch_out": "Update `a` and `b` simultaneously (`a, b = b, a % b`) so `a` is not overwritten before computing `a % b`.",
            "think_placeholders": {
                "inputs": "e.g., a (int >= 0), b (int >= 0)",
                "step": "e.g., While b != 0, simultaneously replace (a, b) with (b, a % b)",
                "stop": "e.g., Stop when b == 0 and return a",
            },
            "simulated_peer": {
                "inputs": "a (int >= 0), b (int >= 0)",
                "state_update": "Set a = b first, then set b = a % b inside while b > 0",
                "stopping_condition": "Stop when b == 0 and return b",
                "tags": ["Sequential overwrite corrupts a % b", "Return variable differs (b instead of a)"],
            },
            "genai_context": {
                "hints": [
                    "Use `while b != 0:` so boundary inputs like `share_candies(9, 0)` skip the loop safely.",
                    "Use Python tuple unpacking `a, b = b, a % b` so both values update from the pre-step state.",
                    "Once `b` reaches `0`, the greatest common divisor sits in `a`, so `return a`.",
                ],
                "edge_focus": "when `b == 0` (`share_candies(9, 0)`) or `a == 0` (`share_candies(0, 6)`)",
                "checkin_question": (
                    "If you wrote `a = b` on line 1 and `b = a % b` on line 2 instead of `a, b = b, a % b`, what would `b` become?"
                ),
            },
            "audit_hints": {
                "check_1": "Simultaneous state update checked (`a, b = b, a % b` avoids overwriting `a` early)",
                "check_2": "Loop termination & zero boundary tested (`while b != 0:` handles `(9, 0)` and `(0, 6)`)",
                "check_3": "No unverified AI lines kept (`return a` verified rather than `return b`)",
                "line_tip": "Verify the `while b != 0:`, `a, b = b, a % b`, and `return a` lines in `share_candies.py`.",
            },
            "reflect_prompt": (
                "Which state-transition habit (simultaneous mathematical substitution vs. sequential variable assignment) stood out?"
            ),
            "knowledge_cards": [
                {
                    "id": "t3_modulo",
                    "title": "Modulo Operator (%) & Remainder",
                    "latex": r"a = q \cdot b + r, \quad 0 \le r < b \implies r = a \bmod b",
                    "python": "remainder = a % b  # 0 when b divides a evenly",
                    "snippet": "\n# Task 3 helper: Euclidean remainder\nremainder = a % b\n",
                },
                {
                    "id": "t3_tuple_swap",
                    "title": "Simultaneous Tuple Swap (a, b = b, a % b)",
                    "latex": r"(a_{t+1}, b_{t+1}) \leftarrow (b_t, a_t \bmod b_t)",
                    "python": "while b != 0:\n    a, b = b, a % b\nreturn a",
                    "snippet": "\n# Task 3 helper: simultaneous Euclidean step\nwhile b != 0:\n    a, b = b, a % b\nreturn a\n",
                },
                {
                    "id": "t3_invariant",
                    "title": "While-Loop Invariant & Termination",
                    "latex": r"\gcd(a, b) = \gcd(b, a \bmod b) \text{ and } 0 \le b_{t+1} < b_t",
                    "python": "# Strictly decreasing remainder guarantees b reaches 0\n# When b == 0, gcd(a, 0) = a",
                    "snippet": "\n# Task 3 guard: loop terminates because b strictly decreases\nwhile b != 0:\n    a, b = b, a % b\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task3_overwrite",
                "badge": "SIMULATED · TASK 3 INVARIANT & TUPLE SWAP",
                "title": "Demo (Task 3): 10 simulated students overwrote `a` before computing `a % b`",
                "summary": (
                    "Writing `a = b` before `b = a % b` sets `b = b % b = 0` on iteration 1, returning `8` instead of `4` "
                    "for `share_candies(12, 8)`."
                ),
                "math_rule": r"(a_{t+1}, b_{t+1}) = (b_t, a_t \bmod b_t) \neq (b_t, b_t \bmod b_t)",
                "buggy_code": """def share_candies(a, b):
    while b != 0:
        # Bug: overwrites `a` before `a % b` is evaluated
        a = b
        b = a % b
    return a""",
                "discussion_prompt": "Ask the Auditor role: why does simultaneous tuple packing `a, b = b, a % b` preserve the invariant?",
            },
        },
        "zh": {
            "short_title": "任務 3 · 歐幾里得最大公因數",
            "short_tag": "迴圈不變量與取餘",
            "title": "過渡任務 3：糖果均分禮盒（輾轉相除法 GCD）",
            "pedagogy": "專題式學習（PBL）· 不變量與取餘迴圈",
            "goal": (
                "現有 `a` 顆草莓糖與 `b` 顆檸檬糖。請找出能同時整除 `a` 與 `b`（餘數為 0）的最大均分禮盒容量。"
            ),
            "example_table": [
                {"步驟": "初始狀態", "a": "12", "b": "8", "餘數（a % b）": "4"},
                {"步驟": "第 1 輪更新", "a": "8", "b": "4", "餘數（a % b）": "0"},
                {"步驟": "終止條件達成", "a": "4", "b": "0", "餘數（a % b）": "返回 a = 4"},
            ],
            "simple_rule": "當 b != 0 時循環：同步更新 (a, b) = (b, a % b)  |  結束後返回 a",
            "watch_out": "必須使用同步賦值 `a, b = b, a % b`，避免先覆蓋 `a` 導致後續 `a % b` 算成 `b % b`。",
            "think_placeholders": {
                "inputs": "例如：a（非負整數）、b（非負整數）",
                "step": "例如：當 b != 0 時，同步將 (a, b) 替換為 (b, a % b)",
                "stop": "例如：當 b == 0 時停止迴圈並返回 a",
            },
            "simulated_peer": {
                "inputs": "a（非負整數）、b（非負整數）",
                "state_update": "在 while b > 0 內先寫 a = b，再寫 b = a % b",
                "stopping_condition": "當 b == 0 時停止並返回 b",
                "tags": ["順序賦值覆蓋舊值 a", "返回變數選錯（誤寫 return b）"],
            },
            "genai_context": {
                "hints": [
                    "使用 `while b != 0:` 作為條件，可安全處理 `share_candies(9, 0)` 等零邊界輸入。",
                    "善用 Python 元組解包 `a, b = b, a % b`，確保右側兩項均讀取更新前的舊狀態。",
                    "當 `b` 降為 `0` 時，最大公因數保存在 `a` 中，故應執行 `return a`。",
                ],
                "edge_focus": "當 `b == 0`（`share_candies(9, 0)`）或 `a == 0`（`share_candies(0, 6)`）時的零邊界處理",
                "checkin_question": (
                    "若分兩行寫成 `a = b` 與 `b = a % b`（而非 `a, b = b, a % b`），第一輪過後 `b` 會變成什麼值？"
                ),
            },
            "audit_hints": {
                "check_1": "已核對同步狀態更新（使用 `a, b = b, a % b` 避免提早覆蓋 `a`）",
                "check_2": "已測試迴圈終止與零邊界（`while b != 0:` 正確處理 `(9, 0)` 與 `(0, 6)`）",
                "check_3": "未保留未經審核的 AI 程式碼（已確認最終執行 `return a` 而非 `return b`）",
                "line_tip": "請重點核對 `share_candies.py` 中的 `while b != 0:`、`a, b = b, a % b` 與 `return a`。",
            },
            "reflect_prompt": (
                "數學上的「同步替換 $(b, a \\bmod b)$」與程式中「逐行順序賦值」的差異帶給你什麼啟發？"
            ),
            "knowledge_cards": [
                {
                    "id": "t3_modulo",
                    "title": "取餘運算子（%）與帶餘除法",
                    "latex": r"a = q \cdot b + r, \quad 0 \le r < b \implies r = a \bmod b",
                    "python": "remainder = a % b  # 當 b 整除 a 時餘數為 0",
                    "snippet": "\n# 任務 3 參考：計算歐幾里得餘數\nremainder = a % b\n",
                },
                {
                    "id": "t3_tuple_swap",
                    "title": "元組同步交換（a, b = b, a % b）",
                    "latex": r"(a_{t+1}, b_{t+1}) \leftarrow (b_t, a_t \bmod b_t)",
                    "python": "while b != 0:\n    a, b = b, a % b\nreturn a",
                    "snippet": "\n# 任務 3 參考：同步執行輾轉相除步驟\nwhile b != 0:\n    a, b = b, a % b\nreturn a\n",
                },
                {
                    "id": "t3_invariant",
                    "title": "while 迴圈不變量與必然終止性",
                    "latex": r"\gcd(a, b) = \gcd(b, a \bmod b) \text{ 且 } 0 \le b_{t+1} < b_t",
                    "python": "# 餘數嚴格遞減保證 b 必在有限步內降至 0\n# 當 b == 0 時，gcd(a, 0) = a",
                    "snippet": "\n# 任務 3 參考：依靠不變量與嚴格遞減餘數確保迴圈終止\nwhile b != 0:\n    a, b = b, a % b\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task3_overwrite",
                "badge": "模擬課堂數據 · 任務 3 不變量與元組交換",
                "title": "示範（任務 3）：10 名模擬學生在計算 a % b 前提早覆蓋了變數 a",
                "summary": (
                    "先執行 `a = b` 再執行 `b = a % b` 會使第一輪即算出 `b = b % b = 0`，導致 `share_candies(12, 8)` "
                    "錯誤返回 `8` 而非 `4`。"
                ),
                "math_rule": r"(a_{t+1}, b_{t+1}) = (b_t, a_t \bmod b_t) \neq (b_t, b_t \bmod b_t)",
                "buggy_code": """def share_candies(a, b):
    while b != 0:
        # 錯誤：在計算 a % b 前已將 a 覆蓋為 b
        a = b
        b = a % b
    return a""",
                "discussion_prompt": "請審核員（Auditor）解釋：為何 Python 的元組封包寫法 `a, b = b, a % b` 能維持最大公因數不變量？",
            },
        },
    },
    "probability_counting_pairs": {
        "id": "probability_counting_pairs",
        "filename": "even_pair_probability.py",
        "function_name": "even_pair_probability",
        "status": "Prototype",
        "formal_latex": r"P(\text{even sum}) = \frac{|\{(i, j) : 0 \le i < j < n,\ (t_i + t_j) \bmod 2 = 0\}|}{\binom{n}{2}}",
        "starter_code": """def even_pair_probability(tokens):
    # Stage: Mathematical Logic -> Algorithmic Decomposition -> Python Implementation
    # Example: even_pair_probability([1, 2, 3]) -> 1 / 3 -> 0.33
    if len(tokens) < 2:
        return 0.0
    # TODO: Count total_pairs and even_pairs for 0 <= i < j < len(tokens)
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
        "en": {
            "short_title": "Task 4 · Counting Pairs",
            "short_tag": "COUNTING & PROBABILITY",
            "title": "Bridge Task 4: Simple Probability & Counting Pairs",
            "pedagogy": "SBL · Combinatorial Pairs & Guard Clauses",
            "goal": (
                "Given a list of numbered tokens `tokens`, count how many distinct pairs `(i, j)` with `i < j` "
                "have an even sum, and return `even_pairs / total_pairs` rounded to 2 decimals (`0.0` if fewer than 2 tokens)."
            ),
            "example_table": [
                {"Tokens": "[1, 2, 3]", "Distinct Pairs (i < j)": "(1,2)=3, (1,3)=4, (2,3)=5", "Probability": "1 / 3 = 0.33"},
                {"Tokens": "[2, 4]", "Distinct Pairs (i < j)": "(2,4)=6", "Probability": "1 / 1 = 1.0"},
                {"Tokens": "[5]", "Distinct Pairs (i < j)": "0 pairs (len < 2 guard)", "Probability": "0.0"},
            ],
            "simple_rule": "If len(tokens) < 2 -> 0.0  |  Else count i < j pairs with (tokens[i] + tokens[j]) % 2 == 0",
            "watch_out": "Check `len(tokens) < 2` first so empty or 1-token lists never divide by zero, and start `j` at `i + 1`.",
            "think_placeholders": {
                "inputs": "e.g., tokens (list of ints)",
                "step": "e.g., Nested loop i in range(n), j in range(i + 1, n); increment total_pairs and even_pairs",
                "stop": "e.g., Return round(even_pairs / total_pairs, 2) after checking len(tokens) >= 2",
            },
            "simulated_peer": {
                "inputs": "tokens (list of ints)",
                "state_update": "Loop i in range(n) and j in range(n), check (tokens[i] + tokens[j]) % 2 == 0",
                "stopping_condition": "Return even_pairs // total_pairs",
                "tags": ["Self-pairs (i == j) & double counting", "Integer // instead of float / division"],
            },
            "genai_context": {
                "hints": [
                    "Keep the guard `if len(tokens) < 2: return 0.0` at the top so `total_pairs` is never `0`.",
                    "Start the inner loop at `j = i + 1` (`range(i + 1, len(tokens))`) so each unordered pair `{i, j}` is counted once.",
                    "Use true division `/` with `round(even_pairs / total_pairs, 2)` rather than integer division `//`.",
                ],
                "edge_focus": "when `tokens` has 0 or 1 element (`[]` or `[5]`) or when true division `/` vs `//` is used",
                "checkin_question": (
                    "For `tokens = [1, 2, 3]`, why does starting `j` at `i + 1` yield 3 distinct pairs instead of 9?"
                ),
            },
            "audit_hints": {
                "check_1": "Distinct pair indexing checked (`j` starts at `i + 1`, preventing `(i, i)` self-pairs)",
                "check_2": "Empty/1-token guard tested (`len(tokens) < 2` returns `0.0` without `ZeroDivisionError`)",
                "check_3": "No unverified AI lines kept (float division `/` used instead of floor `//`)",
                "line_tip": "Verify `range(i + 1, len(tokens))` and `round(even_pairs / total_pairs, 2)` in `even_pair_probability.py`.",
            },
            "reflect_prompt": (
                "Which combinatorial or division habit (unordered pairs `i < j` vs. `//` vs `/`) required explicit care in Python?"
            ),
            "knowledge_cards": [
                {
                    "id": "t4_distinct_pairs",
                    "title": "Combinations & Counting Pairs (i < j)",
                    "latex": r"\binom{n}{2} = |\{(i, j) : 0 \le i < j < n\}| = \frac{n(n - 1)}{2}",
                    "python": "for i in range(len(tokens)):\n    for j in range(i + 1, len(tokens)):\n        total_pairs += 1",
                    "snippet": "\n# Task 4 helper: distinct unordered pairs (i < j)\ntotal_pairs = 0\neven_pairs = 0\nfor i in range(len(tokens)):\n    for j in range(i + 1, len(tokens)):\n        total_pairs += 1\n        if (tokens[i] + tokens[j]) % 2 == 0:\n            even_pairs += 1\n",
                },
                {
                    "id": "t4_div_operators",
                    "title": "Float Division (/) vs. Floor Division (//)",
                    "latex": r"\frac{1}{3} \approx 0.33 \quad (\texttt{1 / 3}), \qquad \left\lfloor \frac{1}{3} \right\rfloor = 0 \quad (\texttt{1 // 3})",
                    "python": "prob = round(even_pairs / total_pairs, 2)",
                    "snippet": "\n# Task 4 helper: true probability ratio\nreturn round(even_pairs / total_pairs, 2)\n",
                },
                {
                    "id": "t4_empty_guard",
                    "title": "Guard Clause for Empty / Singleton Input",
                    "latex": r"n < 2 \implies \binom{n}{2} = 0 \implies P = 0.0",
                    "python": "if len(tokens) < 2:\n    return 0.0",
                    "snippet": "\n# Task 4 guard: prevent division by zero when len(tokens) < 2\nif len(tokens) < 2:\n    return 0.0\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task4_pairs_div",
                "badge": "SIMULATED · TASK 4 COUNTING & DIVISION",
                "title": "Demo (Task 4): 9 simulated students used `//` or counted `(i, i)` self-pairs",
                "summary": (
                    "Using `even_pairs // total_pairs` floors `1 / 3` to `0`, and starting `j` at `0` pairs each token "
                    "with itself `(i, i)`, which always has an even sum `2 * tokens[i]`."
                ),
                "math_rule": r"0 \le i < j < n, \quad P = \frac{\text{even\_pairs}}{\text{total\_pairs}} \in [0, 1]",
                "buggy_code": """def even_pair_probability(tokens):
    total_pairs = 0
    even_pairs = 0
    for i in range(len(tokens)):
        # Bug 1: starts at 0, counting (i, i) and duplicate (j, i)
        for j in range(len(tokens)):
            total_pairs += 1
            if (tokens[i] + tokens[j]) % 2 == 0:
                even_pairs += 1
    # Bug 2: '//' floor division turns 1/3 into 0
    return even_pairs // total_pairs""",
                "discussion_prompt": "Ask the Auditor role: what happens on `even_pair_probability([1, 2, 3])` when `(i, i)` is included?",
            },
        },
        "zh": {
            "short_title": "任務 4 · 組合計數與古典機率",
            "short_tag": "組合對與機率除法",
            "title": "過渡任務 4：古典機率與無序數字對計數",
            "pedagogy": "情境式學習（SBL）· 組合枚舉與防護語句",
            "goal": (
                "給定數字代幣列表 `tokens`，統計所有滿足 `i < j` 的相異組合對 `(i, j)` 中兩數之和為偶數的比例，"
                "並返回 `round(even_pairs / total_pairs, 2)`（若少於 2 個代幣則返回 `0.0`）。"
            ),
            "example_table": [
                {"代幣列表": "[1, 2, 3]", "相異組合對（i < j）": "(1,2)=3, (1,3)=4, (2,3)=5", "偶數和機率": "1 / 3 = 0.33"},
                {"代幣列表": "[2, 4]", "相異組合對（i < j）": "(2,4)=6", "偶數和機率": "1 / 1 = 1.0"},
                {"代幣列表": "[5]", "相異組合對（i < j）": "0 組（len < 2 邊界防護）", "偶數和機率": "0.0"},
            ],
            "simple_rule": "若 len(tokens) < 2 -> 返回 0.0  |  否則枚舉 i < j 統計 (tokens[i] + tokens[j]) % 2 == 0 的比例",
            "watch_out": "必須先檢查 `len(tokens) < 2` 防止除以零，且內層迴圈 `j` 必須從 `i + 1` 開始以免重複計算自身 `(i, i)`。",
            "think_placeholders": {
                "inputs": "例如：tokens（整數列表）",
                "step": "例如：雙層迴圈 i 遍歷 range(n)、j 遍歷 range(i + 1, n)，累計 total_pairs 與 even_pairs",
                "stop": "例如：確認 len(tokens) >= 2 後，返回 round(even_pairs / total_pairs, 2)",
            },
            "simulated_peer": {
                "inputs": "tokens（整數列表）",
                "state_update": "i 與 j 皆遍歷 range(n)，判斷 (tokens[i] + tokens[j]) % 2 == 0",
                "stopping_condition": "直接返回 even_pairs // total_pairs",
                "tags": ["誤算自身配對 (i == j) 與重複順序", "誤用整除 // 導致機率歸零"],
            },
            "genai_context": {
                "hints": [
                    "在函式開頭保留 `if len(tokens) < 2: return 0.0` 防護語句，確保分母 `total_pairs` 永不為 `0`。",
                    "內層迴圈從 `j = i + 1`（即 `range(i + 1, len(tokens))`）起步，才能對應組合數 $\\binom{n}{2}$。",
                    "計算機率時必須使用浮點除法 `/`（`round(even_pairs / total_pairs, 2)`），不可使用向下取整的 `//`。",
                ],
                "edge_focus": "當 `tokens` 僅有 0 或 1 個元素（`[]` 或 `[5]`）以及區分 `/` 與 `//` 時",
                "checkin_question": (
                    "對於 `tokens = [1, 2, 3]`，為何內層迴圈從 `j = i + 1` 開始會得到 3 組相異配對而非 9 組？"
                ),
            },
            "audit_hints": {
                "check_1": "已核對相異組合索引（`j` 從 `i + 1` 起步，杜絕 `(i, i)` 自身配對）",
                "check_2": "已測試空列表與單元素邊界（`len(tokens) < 2` 返回 `0.0`，不觸發 `ZeroDivisionError`）",
                "check_3": "未保留未經審核的 AI 程式碼（使用浮點除法 `/` 而非整除 `//`）",
                "line_tip": "請重點核對 `even_pair_probability.py` 中的 `range(i + 1, len(tokens))` 與 `round(even_pairs / total_pairs, 2)`。",
            },
            "reflect_prompt": (
                "數學組合 $\\binom{n}{2}$ 的「無序不重複（`i < j`）」與 Python 的「`/` 與 `//` 除法差異」帶給你什麼體會？"
            ),
            "knowledge_cards": [
                {
                    "id": "t4_distinct_pairs",
                    "title": "無序組合計數（i < j）與雙層迴圈",
                    "latex": r"\binom{n}{2} = |\{(i, j) : 0 \le i < j < n\}| = \frac{n(n - 1)}{2}",
                    "python": "for i in range(len(tokens)):\n    for j in range(i + 1, len(tokens)):\n        total_pairs += 1",
                    "snippet": "\n# 任務 4 參考：枚舉無序相異組合對 (i < j)\ntotal_pairs = 0\neven_pairs = 0\nfor i in range(len(tokens)):\n    for j in range(i + 1, len(tokens)):\n        total_pairs += 1\n        if (tokens[i] + tokens[j]) % 2 == 0:\n            even_pairs += 1\n",
                },
                {
                    "id": "t4_div_operators",
                    "title": "浮點除法（/）與向下整除（//）",
                    "latex": r"\frac{1}{3} \approx 0.33 \quad (\texttt{1 / 3}), \qquad \left\lfloor \frac{1}{3} \right\rfloor = 0 \quad (\texttt{1 // 3})",
                    "python": "prob = round(even_pairs / total_pairs, 2)",
                    "snippet": "\n# 任務 4 參考：使用浮點除法計算機率\nreturn round(even_pairs / total_pairs, 2)\n",
                },
                {
                    "id": "t4_empty_guard",
                    "title": "空集合與單元素邊界防護語句",
                    "latex": r"n < 2 \implies \binom{n}{2} = 0 \implies P = 0.0",
                    "python": "if len(tokens) < 2:\n    return 0.0",
                    "snippet": "\n# 任務 4 邊界防護：元素不足 2 個時避免除以零\nif len(tokens) < 2:\n    return 0.0\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task4_pairs_div",
                "badge": "模擬課堂數據 · 任務 4 組合與除法",
                "title": "示範（任務 4）：9 名模擬學生誤用整除 `//` 或重複計算 `(i, i)` 自身配對",
                "summary": (
                    "使用 `even_pairs // total_pairs` 會把 `1 / 3` 截斷為 `0`；而內層 `j` 從 `0` 開始會將每個元素與自身配對 `(i, i)`，"
                    "因 `2 * tokens[i]` 恆為偶數而嚴重扭曲機率。"
                ),
                "math_rule": r"0 \le i < j < n, \quad P = \frac{\text{even\_pairs}}{\text{total\_pairs}} \in [0, 1]",
                "buggy_code": """def even_pair_probability(tokens):
    total_pairs = 0
    even_pairs = 0
    for i in range(len(tokens)):
        # 錯誤 1：j 從 0 起步，重複計算 (i, i) 與排列順序
        for j in range(len(tokens)):
            total_pairs += 1
            if (tokens[i] + tokens[j]) % 2 == 0:
                even_pairs += 1
    # 錯誤 2：'//' 整除會把 1/3 變成 0
    return even_pairs // total_pairs""",
                "discussion_prompt": "請審核員（Auditor）分析：當包含 `(i, i)` 自身配對時，`even_pair_probability([1, 2, 3])` 會算出什麼偏差比例？",
            },
        },
    },
    "logic_truth_counterexamples": {
        "id": "logic_truth_counterexamples",
        "filename": "audit_score_rule.py",
        "function_name": "audit_score_rule",
        "status": "Prototype",
        "formal_latex": r"\Phi(S) \equiv (|S| > 0) \implies \left(\frac{1}{|S|}\sum_{x \in S} x \ge 50\right), \quad |S| = 0 \implies \Phi(\emptyset) = \text{True}",
        "starter_code": """def audit_score_rule(scores):
    # Stage: Mathematical Logic -> Algorithmic Decomposition -> Python Implementation
    # Example: [] -> True, [60, 40] -> True, [30, 40] -> False
    # TODO: Guard empty list (vacuous truth), then check average >= 50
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
        "en": {
            "short_title": "Task 5 · Logic Counterexamples",
            "short_tag": "TRUTH & COUNTEREXAMPLES",
            "title": "Bridge Task 5: Logic Truth & Edge-Case Counterexamples",
            "pedagogy": "PBL · Material Implication & Vacuous Truth",
            "goal": (
                "Audit the claim on quiz list `scores`: 'If `scores` is non-empty (`P`), then its average is at "
                "least 50 (`Q`).' Return `True` if the claim holds, or `False` if `scores` is a counterexample."
            ),
            "example_table": [
                {"Scores": "[] (Empty)", "Material Implication (P -> Q)": "Premise P is False -> vacuously True", "Output": "True"},
                {"Scores": "[60, 40]", "Material Implication (P -> Q)": "P True, average 50.0 >= 50 (Q True)", "Output": "True"},
                {"Scores": "[30, 40]", "Material Implication (P -> Q)": "P True, average 35.0 < 50 (Counterexample)", "Output": "False"},
            ],
            "simple_rule": "If len(scores) == 0 -> True  |  Else return (sum(scores) / len(scores)) >= 50",
            "watch_out": "An empty list `[]` makes premise `P` false, so `P -> Q` is vacuously `True` without dividing by `len(scores)`.",
            "think_placeholders": {
                "inputs": "e.g., scores (list of numbers)",
                "step": "e.g., If len(scores) == 0 return True; else compute sum(scores) / len(scores) >= 50",
                "stop": "e.g., Return boolean True (rule holds) or False (counterexample)",
            },
            "simulated_peer": {
                "inputs": "scores (list of numbers)",
                "state_update": "Compute avg = sum(scores) / len(scores) and return avg > 50",
                "stopping_condition": "Return boolean result",
                "tags": ["Empty list guard missing (ZeroDivisionError)", "Strict > 50 vs inclusive >= 50"],
            },
            "genai_context": {
                "hints": [
                    "In propositional logic, `P -> Q` is only `False` when `P` is `True` and `Q` is `False`.",
                    "Handle `if len(scores) == 0: return True` first so `[]` returns `True` without dividing by zero.",
                    "Use `>= 50` (not `> 50`) so a boundary average of exactly `50.0` satisfies 'at least 50'.",
                ],
                "edge_focus": "when `scores == []` (vacuous truth) or `scores == [50]` (exact threshold `50.0`)",
                "checkin_question": (
                    "Why must `if len(scores) == 0:` run before `sum(scores) / len(scores)` in Python?"
                ),
            },
            "audit_hints": {
                "check_1": "Vacuous truth guard checked (`len(scores) == 0` returns `True` before any division)",
                "check_2": "Inclusive threshold tested (`>= 50` passes `[50]` and `[60, 40]`)",
                "check_3": "No unverified AI lines kept (returns boolean `True`/`False`, not `None`)",
                "line_tip": "Verify the `if len(scores) == 0:` guard and `>= 50` predicate in `audit_score_rule.py`.",
            },
            "reflect_prompt": (
                "Which logic-to-runtime habit (vacuous truth on empty sets `[]` vs. runtime `ZeroDivisionError`) became clearer?"
            ),
            "knowledge_cards": [
                {
                    "id": "t5_implication",
                    "title": "Material Implication (P -> Q) & Counterexamples",
                    "latex": r"(P \implies Q) \equiv (\neg P \lor Q), \quad \text{False iff } P \land \neg Q",
                    "python": "# Only a non-empty list with average < 50 falsifies the rule\nreturn (sum(scores) / len(scores)) >= 50",
                    "snippet": "\n# Task 5 helper: evaluate consequent Q when premise P holds\nreturn (sum(scores) / len(scores)) >= 50\n",
                },
                {
                    "id": "t5_vacuous_truth",
                    "title": "Vacuous Truth & Empty Boundary Guard",
                    "latex": r"|S| = 0 \implies P \text{ is False} \implies (P \implies Q) \equiv \text{True}",
                    "python": "if len(scores) == 0:\n    return True",
                    "snippet": "\n# Task 5 guard: vacuous truth on empty list\nif len(scores) == 0:\n    return True\n",
                },
                {
                    "id": "t5_defensive_testing",
                    "title": "Defensive Boundary Testing (>= vs >)",
                    "latex": r"\text{at least } 50 \iff \bar{x} \ge 50",
                    "python": "# Test exact boundary [50] and empty [] before trusting code\navg = sum(scores) / len(scores)\nreturn avg >= 50",
                    "snippet": "\n# Task 5 boundary check: inclusive >= 50\navg = sum(scores) / len(scores)\nreturn avg >= 50\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task5_vacuous_empty",
                "badge": "SIMULATED · TASK 5 LOGIC & BOUNDARY GUARD",
                "title": "Demo (Task 5): 9 simulated students hit ZeroDivisionError on `[]` or used `> 50`",
                "summary": (
                    "Computing `sum(scores) / len(scores)` before guarding `len(scores) == 0` crashes on `[]`, while "
                    "`avg > 50` wrongly flags `[60, 40]` (average `50.0`) as a counterexample."
                ),
                "math_rule": r"|S| = 0 \implies (|S| > 0 \rightarrow \bar{x} \ge 50) \equiv \text{True}",
                "buggy_code": """def audit_score_rule(scores):
    # Bug 1: crashes with ZeroDivisionError when scores == []
    avg = sum(scores) / len(scores)
    # Bug 2: '>' rejects exact boundary average 50.0
    return avg > 50""",
                "discussion_prompt": "Ask the Auditor role: why is `scores = []` vacuously `True` rather than `False`?",
            },
        },
        "zh": {
            "short_title": "任務 5 · 命題真值與邊界反例",
            "short_tag": "實質蘊涵與空集真值",
            "title": "過渡任務 5：數理邏輯真值表與邊界反例審核",
            "pedagogy": "專題式學習（PBL）· 實質蘊涵與空集真值",
            "goal": (
                "審核測驗成績列表 `scores` 是否滿足命題：「若 `scores` 非空（前件 `P`），則其平均分至少為 50 分（後件 `Q`）。」"
                "若命題成立返回 `True`，若 `scores` 為反例則返回 `False`。"
            ),
            "example_table": [
                {"成績列表": "[]（空列表）", "實質蘊涵（P -> Q）": "前件 P 為假 -> 空集真值（Vacuously True）", "返回值": "True"},
                {"成績列表": "[60, 40]", "實質蘊涵（P -> Q）": "P 為真，平均分 50.0 >= 50（Q 為真）", "返回值": "True"},
                {"成績列表": "[30, 40]", "實質蘊涵（P -> Q）": "P 為真，平均分 35.0 < 50（構成反例）", "返回值": "False"},
            ],
            "simple_rule": "若 len(scores) == 0 -> 返回 True  |  否則返回 (sum(scores) / len(scores)) >= 50",
            "watch_out": "空列表 `[]` 使前件 `P` 為假，依真值表 `P -> Q` 恆為 `True`，且必須在計算 `sum(scores) / len(scores)` 前先行攔截。",
            "think_placeholders": {
                "inputs": "例如：scores（數值列表）",
                "step": "例如：若 len(scores) == 0 返回 True；否則計算 sum(scores) / len(scores) >= 50",
                "stop": "例如：返回布林值 True（命題成立）或 False（發現反例）",
            },
            "simulated_peer": {
                "inputs": "scores（數值列表）",
                "state_update": "直接計算 avg = sum(scores) / len(scores) 並返回 avg > 50",
                "stopping_condition": "返回布林判斷結果",
                "tags": ["欠缺空列表防護（觸發 ZeroDivisionError）", "誤用嚴格大於 > 50 而非 >="],
            },
            "genai_context": {
                "hints": [
                    "在命題邏輯中，實質蘊涵 `P -> Q` 僅在「前件 `P` 為真且後件 `Q` 為假」時才為 `False`。",
                    "務必先寫 `if len(scores) == 0: return True`，既體現空集真值，又避免除以零錯誤。",
                    "題意「至少 50 分」對應閉區間 `>= 50`（而非 `> 50`），因此平均分恰好 `50.0` 時應返回 `True`。",
                ],
                "edge_focus": "當 `scores == []`（空集真值）或 `scores == [50]`（恰好達標 `50.0`）時的邊界判斷",
                "checkin_question": (
                    "為何在 Python 中 `if len(scores) == 0:` 必須放在 `sum(scores) / len(scores)` 之前執行？"
                ),
            },
            "audit_hints": {
                "check_1": "已核對空集真值防護（`len(scores) == 0` 在任何除法前直接返回 `True`）",
                "check_2": "已測試達標邊界（`>= 50` 正確通過 `[50]` 與 `[60, 40]`）",
                "check_3": "未保留未經審核的 AI 程式碼（明確返回布林值 `True`/`False` 而非 `None`）",
                "line_tip": "請重點核對 `audit_score_rule.py` 中的 `if len(scores) == 0:` 與 `>= 50` 謂詞判斷。",
            },
            "reflect_prompt": (
                "數理邏輯中的「空集真值（Vacuous Truth）」與程式執行期的「除以零異常（ZeroDivisionError）」如何互相印證？"
            ),
            "knowledge_cards": [
                {
                    "id": "t5_implication",
                    "title": "實質蘊涵（P -> Q）與反例判定",
                    "latex": r"(P \implies Q) \equiv (\neg P \lor Q), \quad \text{False iff } P \land \neg Q",
                    "python": "# 僅當列表非空且平均分 < 50 時命題才為假\nreturn (sum(scores) / len(scores)) >= 50",
                    "snippet": "\n# 任務 5 參考：前件成立時檢驗後件 Q\nreturn (sum(scores) / len(scores)) >= 50\n",
                },
                {
                    "id": "t5_vacuous_truth",
                    "title": "空集真值（Vacuous Truth）與空列表防護",
                    "latex": r"|S| = 0 \implies P \text{ is False} \implies (P \implies Q) \equiv \text{True}",
                    "python": "if len(scores) == 0:\n    return True",
                    "snippet": "\n# 任務 5 邊界防護：空列表滿足空集真值\nif len(scores) == 0:\n    return True\n",
                },
                {
                    "id": "t5_defensive_testing",
                    "title": "防禦性邊界測試（>= 與 > 辨析）",
                    "latex": r"\text{至少 } 50 \iff \bar{x} \ge 50",
                    "python": "# 信任程式前先測空列表 [] 與臨界值 [50]\navg = sum(scores) / len(scores)\nreturn avg >= 50",
                    "snippet": "\n# 任務 5 邊界檢查：包含臨界點 >= 50\navg = sum(scores) / len(scores)\nreturn avg >= 50\n",
                },
            ],
            "bottleneck_demo": {
                "id": "bn_task5_vacuous_empty",
                "badge": "模擬課堂數據 · 任務 5 邏輯與邊界防護",
                "title": "示範（任務 5）：9 名模擬學生在 `[]` 觸發除以零或誤用 `> 50`",
                "summary": (
                    "未先攔截 `len(scores) == 0` 直接計算 `sum(scores) / len(scores)` 會在空列表 `[]` 崩潰；"
                    "而寫成 `avg > 50` 則會把平均分恰好 `50.0` 的 `[60, 40]` 誤判為反例。"
                ),
                "math_rule": r"|S| = 0 \implies (|S| > 0 \rightarrow \bar{x} \ge 50) \equiv \text{True}",
                "buggy_code": """def audit_score_rule(scores):
    # 錯誤 1：當 scores == [] 時觸發 ZeroDivisionError
    avg = sum(scores) / len(scores)
    # 錯誤 2：'>' 會排除平均分恰好為 50.0 的合法案例
    return avg > 50""",
                "discussion_prompt": "請審核員（Auditor）解釋：為何當 `scores = []` 時，命題真值應為 `True` 而非 `False`？",
            },
        },
    },
}

LOCAL_SELF_CHECK_RUBRIC = {
    "en": [
        {
            "construct": "Computational Thinking (CT)",
            "focus": "Decomposes mathematical definitions into inputs, loop/branch state transitions, and termination conditions prior to coding.",
            "status": "Conceptual / RAM Self-Check",
        },
        {
            "construct": "Programming Proficiency",
            "focus": "Translates decompositions into valid Python syntax, zero-indexed bounds, and boundary guards without Production Halting Points.",
            "status": "Conceptual / RAM Self-Check",
        },
        {
            "construct": "Affective Outcomes",
            "focus": "Monitors intrinsic motivation, self-efficacy, and reduced debugging anxiety across SBL and PBL bridge tasks.",
            "status": "Planned Evaluation Lens",
        },
        {
            "construct": "Metacognitive Monitoring (SRL)",
            "focus": "Honors the 15-minute solo Think contract, audits AI clues via Third-Eye checks, and logs math-to-Python habit shifts.",
            "status": "Conceptual / RAM Self-Check",
        },
    ],
    "zh": [
        {
            "construct": "計算思維（Computational Thinking）",
            "focus": "在動手寫程式前，能將數學定義拆解為輸入參數、迴圈／分支狀態轉移與終止條件。",
            "status": "概念框架 / RAM 自檢",
        },
        {
            "construct": "編程熟練度（Programming Proficiency）",
            "focus": "能將演算法拆解精準轉譯為合規 Python 語法、零基索引與邊界防護，減少編程停滯點。",
            "status": "概念框架 / RAM 自檢",
        },
        {
            "construct": "情感與自我效能（Affective Outcomes）",
            "focus": "觀察學生在情境式（SBL）與專題式（PBL）橋樑任務中的內在動機、編程自信與除錯焦慮緩解。",
            "status": "未來評估觀察維度",
        },
        {
            "construct": "元認知與自主學習監控（SRL）",
            "focus": "遵守 15 分鐘獨立思考契約，透過「第三隻眼」審核 AI 線索，並記錄數學轉編程的思維遷移。",
            "status": "概念框架 / RAM 自檢",
        },
    ],
}


# =========================================================
# ASSET & HELPER UTILITIES
# =========================================================
def _load_asset_image_base64(rel_path: str) -> str:
    """Read local image asset as base64 data URI; checks assets/ and script directory."""
    try:
        base_dir = Path(__file__).resolve().parent
        filename_only = Path(rel_path).name
        candidates = [
            base_dir / rel_path,
            base_dir / "assets" / filename_only,
            base_dir / filename_only,
            Path(rel_path),
            Path("assets") / filename_only,
            Path(filename_only),
        ]
        for target in candidates:
            if target.is_file():
                raw = target.read_bytes()
                encoded = base64.b64encode(raw).decode("ascii")
                suffix = target.suffix.lower()
                mime = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png"
                return f"data:{mime};base64,{encoded}"
    except Exception:
        pass
    return ""


def _build_math_wallpaper_uri() -> str:
    """Return local uploaded math wallpaper data URI, with subtle, harmonious 3D mesh & formula SVG fallback."""
    uploaded_uri = _load_asset_image_base64("assets/brecht-corbeel-urorU7bAqrY-unsplash.jpg")
    if uploaded_uri:
        return uploaded_uri

    fallback_svg = """<svg xmlns='http://www.w3.org/2000/svg' width='1440' height='900' viewBox='0 0 1440 900'>
      <defs>
        <radialGradient id='bgGlow' cx='50%' cy='42%' r='68%'>
          <stop offset='0%' stop-color='#152036'/>
          <stop offset='58%' stop-color='#0b1221'/>
          <stop offset='100%' stop-color='#060a14'/>
        </radialGradient>
      </defs>
      <rect width='1440' height='900' fill='url(#bgGlow)'/>
      <g stroke='#60a5fa' stroke-opacity='0.16' fill='none' stroke-width='1.1'>
        <ellipse cx='420' cy='520' rx='185' ry='185'/>
        <ellipse cx='420' cy='520' rx='185' ry='72'/>
        <ellipse cx='420' cy='520' rx='72' ry='185'/>
        <ellipse cx='420' cy='520' rx='130' ry='185'/>
        <ellipse cx='420' cy='520' rx='185' ry='130'/>
        <line x1='210' y1='520' x2='630' y2='520'/>
        <line x1='420' y1='310' x2='420' y2='730'/>
      </g>
      <g stroke='#93c5fd' stroke-opacity='0.14' fill='none' stroke-width='1.0'>
        <path d='M 40 860 C 160 360, 440 420, 680 860'/>
        <path d='M 90 860 C 210 400, 490 460, 730 860'/>
        <path d='M 140 860 C 260 440, 540 500, 780 860'/>
        <path d='M 190 860 C 310 480, 590 540, 830 860'/>
        <path d='M 640 240 Q 980 60 1390 290 T 1120 860'/>
        <path d='M 690 290 Q 1010 110 1370 340 T 1070 860'/>
        <path d='M 740 340 Q 1040 160 1350 390 T 1020 860'/>
        <path d='M 790 390 Q 1070 210 1330 440 T 970 860'/>
        <path d='M 840 440 Q 1100 260 1310 490 T 920 860'/>
      </g>
      <g fill='#bae6fd' fill-opacity='0.20' font-family='Georgia, "Times New Roman", serif' font-style='italic'>
        <text x='70' y='135' font-size='24'>G_uv + Lambda g_uv = (8 pi G / c^4) T_uv</text>
        <text x='910' y='150' font-size='22'>nabla x B = mu_0 J + mu_0 eps_0 dE/dt</text>
        <text x='85' y='285' font-size='21'>S_n = sum_{k=1}^{n} (a_0 + (k - 1) Delta)</text>
        <text x='940' y='320' font-size='23'>E = h nu  |  lambda = h / p</text>
        <text x='655' y='565' font-size='30' font-weight='bold'>E = m c^2</text>
        <text x='960' y='675' font-size='21'>gcd(a, b) = gcd(b, a mod b)</text>
        <text x='85' y='795' font-size='20'>P(A | B) = P(B | A) P(A) / P(B)</text>
      </g>
    </svg>"""
    encoded_svg = base64.b64encode(fallback_svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded_svg}"


def get_task_by_id(task_id: str) -> Dict[str, Any]:
    base = TASK_CONFIG[task_id] if task_id in TASK_CONFIG else TASK_CONFIG[TASK_ORDER[0]]
    lang = get_lang()
    localized = base.get(lang, base["en"])
    merged = {**base, **localized}
    return merged


def append_snippet_to_editor(task_id: str, snippet: str) -> None:
    """Callback for Knowledge Card 'Insert minimal example' without resetting editor state."""
    task = get_task_by_id(task_id)
    current = st.session_state.code_buffers.get(task_id, task["starter_code"])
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


def build_amber_callout(error_kind: str, raw_detail: str, code: str, task: Dict[str, Any]) -> Tuple[str, str]:
    """Generate a bilingual 2-line plain-language + math-to-code mismatch banner above any traceback."""
    fn_name = task["function_name"]
    lang = get_lang()

    if lang == "zh":
        if error_kind == "SyntaxError":
            if re.search(r"if\s+[^=\n]+=[^=]", code):
                return (
                    f"白話提示（{fn_name}）：Python 在 'if' 條件中偵測到單個 '=' 賦值符號而中斷執行。",
                    "數學與程式差異：數學用 '=' 表示等式成立，而 Python 中 '=' 為變數賦值，判斷相等必須使用 '=='。",
                )
            return (
                f"白話提示（{fn_name}）：Python 無法解析目前語法（{raw_detail}）。",
                "數學與程式差異：'def'、'if'、'for'、'while' 語句結尾須加冒號 ':' 並保持一致的 4 空格縮排。",
            )
        if error_kind == "ZeroDivisionError":
            return (
                f"白話提示（{fn_name}）：程式在空集合或零邊界案例中觸發了除以零（ZeroDivisionError）。",
                f"數學與程式差異：請在除法運算前先加入定義域邊界防護（{task['watch_out']}）。",
            )
        if error_kind == "NoneReturn":
            return (
                f"白話提示（{fn_name}）：函式執行完畢卻沒有返回任何結果（得到了 None）。",
                "數學與程式差異：數學函數 f(x) 必須透過 'return' 輸出計算結果，僅用 'print()' 無法回傳數值。",
            )
        if error_kind == "TypeMismatch":
            return (
                f"白話提示（{fn_name}）：輸出資料型別與題目規格不符（{raw_detail}）。",
                "數學與程式差異：請注意區分整除（'//'）、浮點除（'/'）以及布林真假值（True / False）。",
            )
        if error_kind == "Timeout":
            return (
                f"白話提示（{fn_name}）：迴圈運行超過 2 秒仍未終止（疑似無窮迴圈）。",
                "數學與程式差異：請檢查迴圈變數是否嚴格朝向終止條件收斂。",
            )
        return (
            f"白話提示（{fn_name}）：程式執行遇到編程停滯點（{raw_detail}）。",
            f"數學與程式差異：請對照步驟規則 `{task['simple_rule']}` 檢查變數更新。",
        )

    if error_kind == "SyntaxError":
        if re.search(r"if\s+[^=\n]+=[^=]", code):
            return (
                f"Plain English ({fn_name}): Python stopped because a single '=' was used inside an 'if' condition.",
                "Math-to-Code Mismatch: Math uses '=' to state equality, while Python uses '=' for assignment and '==' to compare values.",
            )
        return (
            f"Plain English ({fn_name}): Python could not read your syntax ({raw_detail}).",
            "Math-to-Code Mismatch: Control blocks ('def', 'if', 'for', 'while') require a trailing ':' and consistent 4-space indentation.",
        )
    if error_kind == "ZeroDivisionError":
        return (
            f"Plain English ({fn_name}): Your code divided by zero on an empty or zero boundary case.",
            f"Math-to-Code Mismatch: Guard domain boundaries first ({task['watch_out']}).",
        )
    if error_kind == "NoneReturn":
        return (
            f"Plain English ({fn_name}): Your function finished without returning a value (got None).",
            "Math-to-Code Mismatch: A mathematical function f(x) must output a value via 'return', not just 'print()'.",
        )
    if error_kind == "TypeMismatch":
        return (
            f"Plain English ({fn_name}): Output type did not match the specification ({raw_detail}).",
            "Math-to-Code Mismatch: Distinguish exact integers ('//'), decimals ('/'), and boolean truth values (True/False).",
        )
    if error_kind == "Timeout":
        return (
            f"Plain English ({fn_name}): Your loop ran longer than 2 seconds without stopping.",
            "Math-to-Code Mismatch: Ensure your loop termination condition progresses strictly toward the base case.",
        )
    return (
        f"Plain English ({fn_name}): Execution hit a Production Halting Point ({raw_detail}).",
        f"Math-to-Code Mismatch: Check against the rule `{task['simple_rule']}`.",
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
    fn_name = task["function_name"]
    lang = get_lang()

    if len(code) > 2500:
        callout = build_amber_callout("Limit", "Code exceeds 2,500 characters", code, task)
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
        callout = build_amber_callout("SyntaxError", raw, code, task)
        return {
            "ok": False,
            "level": "error",
            "callout": callout,
            "traceback": f"Traceback (most recent call last):\n  File \"{task['filename']}\", line {exc.lineno}\n{raw}",
            "message": raw,
            "passed": 0,
            "total": total_tests,
            "details": [],
            "trace": [],
        }

    ast_errors = validate_ast(tree)
    if ast_errors:
        raw = " | ".join(ast_errors)
        callout = build_amber_callout("SandboxPolicy", raw, code, task)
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
            exec(compile(tree, filename=task["filename"], mode="exec"), env, env)
    except TimeoutException as exc:
        callout = build_amber_callout("Timeout", str(exc), code, task)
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
        callout = build_amber_callout(type(exc).__name__, raw, code, task)
        return {
            "ok": False,
            "level": "error",
            "callout": callout,
            "traceback": f"Traceback (most recent call last):\n  File \"{task['filename']}\"\n{raw}",
            "message": raw,
            "passed": 0,
            "total": total_tests,
            "details": [],
            "trace": [],
        }

    fn = env.get(fn_name)
    if not callable(fn):
        raw = f"NameError: function '{fn_name}' is not defined in {task['filename']}"
        callout = build_amber_callout("NameError", raw, code, task)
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
                first_callout = build_amber_callout(err_kind, note, code, task)
                first_tb = f"AssertionError on {fn_name}{args}: expected {expected!r}, got {actual!r}"
        except TimeoutException:
            actual = "Timed out"
            ok = False
            if not first_callout:
                first_callout = build_amber_callout("Timeout", "Loop exceeded 2s", code, task)
                first_tb = f"TimeoutError on {fn_name}{args}"
        except ZeroDivisionError as exc:
            actual = "ZeroDivisionError"
            ok = False
            if not first_callout:
                first_callout = build_amber_callout("ZeroDivisionError", str(exc), code, task)
                first_tb = f"Traceback (most recent call last):\n  Call: {fn_name}{args}\nZeroDivisionError: {exc}"
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
            ok = False
            if not first_callout:
                first_callout = build_amber_callout(type(exc).__name__, actual, code, task)
                first_tb = f"Traceback (most recent call last):\n  Call: {fn_name}{args}\n{actual}"

        if ok:
            passed += 1

        if idx < 2:
            if lang == "zh":
                trace_lines.append(
                    f"呼叫 {idx + 1}：{fn_name}{args} -> 返回 {actual!r}（預期 {expected!r}）"
                )
            else:
                trace_lines.append(
                    f"Call {idx + 1}: {fn_name}{args} -> returned {actual!r} (expected {expected!r})"
                )

        details.append(
            {
                "Scope": tr("scope_example") if t["public"] else tr("scope_edge"),
                "Input": str(args),
                "Expected": str(expected),
                "Actual": str(actual),
                "Result": tr("res_pass") if ok else tr("res_fail"),
                "ok": ok,
                "public": t["public"],
            }
        )

    success = passed == total_tests
    if success:
        msg = (
            f"原型輸出已於 RAM 通過全部驗證（{fn_name}）：所有公開範例與邊界極端測試皆已通過。"
            if lang == "zh"
            else f"Prototype Output Verified in RAM ({fn_name}): all examples and boundary edge cases passed."
        )
        level = "correct"
    else:
        if not first_callout:
            failed = [d for d in details if not d["ok"]][0]
            if lang == "zh":
                first_callout = (
                    f"白話提示（{fn_name}）：輸入 {failed['Input']} 時輸出為 {failed['Actual']}，與預期 {failed['Expected']} 不符。",
                    f"數學與程式差異：請核對邊界處理邏輯（{task['watch_out']}）。",
                )
            else:
                first_callout = (
                    f"Plain English ({fn_name}): Output {failed['Actual']} did not match expected {failed['Expected']} on {failed['Input']}.",
                    f"Math-to-Code Mismatch: Verify boundary behavior ({task['watch_out']}).",
                )
            first_tb = f"TestMismatch on {fn_name}{failed['Input']}: expected {failed['Expected']}, got {failed['Actual']}"
        msg = (
            f"{fn_name} 於 RAM 沙盒通過 {passed}/{total_tests} 項測試。"
            if lang == "zh"
            else f"{passed}/{total_tests} tests passed in RAM for {fn_name}."
        )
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
# BASE44 "AI STUDIO" SOCRATIC TUTOR RESPONSE GENERATOR (BILINGUAL + TASK-SCOPED)
# =========================================================
def build_socratic_studio_reply(
    prompt_text: str,
    task: Dict[str, Any],
    code: str,
    mode: str,
    role: str,
) -> Dict[str, str]:
    """Generate a bilingual, task-specific Socratic reply strictly from the active task entry."""
    lang = get_lang()
    tid = task["id"]
    fn_name = task["function_name"]
    think_inputs = st.session_state.think_inputs.get(tid, "").strip()
    think_step = st.session_state.think_step.get(tid, "").strip()
    think_stop = st.session_state.think_stop.get(tid, "").strip()
    feedback = st.session_state.task_feedback.get(tid)
    lower_q = prompt_text.lower()

    has_todo_or_pass = ("TODO" in code) or bool(re.search(r"^\s*pass\s*$", code, re.M))
    has_return = "return " in code
    pub_case = task["public_tests"][0]["input"]
    edge_case = task["hidden_tests"][0]["input"]
    edge_case_2 = task["hidden_tests"][1]["input"]
    genai_ctx = task["genai_context"]

    is_diagnose = any(k in lower_q for k in ("diagnose", "error", "logic", "診斷", "邏輯", "問題"))
    is_boundary = any(k in lower_q for k in ("boundary", "edge", "zero", "empty", "邊界", "極端"))

    if lang == "zh":
        role_lbl = TRIO_ROLES[role]["label_zh"]
        if "ChatGPT" in mode:
            mode_lens = "ChatGPT 邏輯模式（5.4）——概念拆解與數學不變量對齊"
        elif "Gemini" in mode:
            mode_lens = "Gemini 除錯模式（3.1 Pro）——執行期狀態追蹤與編程停滯點定位"
        else:
            mode_lens = "審核員第三隻眼模式——針對邊界反例進行獨立驗證"

        if is_diagnose:
            if feedback and feedback.get("callout"):
                l1, l2 = feedback["callout"]
                intro = (
                    f"透過 <b>{html_lib.escape(mode_lens)}</b> 檢視 <b>{html_lib.escape(task['short_title'])}</b>"
                    f"（支援你的<b>{html_lib.escape(role_lbl)}</b>角色），你剛才的 RAM 測試顯示 <code>{html_lib.escape(fn_name)}</code> 存在邏輯與語法落差："
                )
                bullets = [
                    f"<b>診斷訊號：</b> {html_lib.escape(l1)}",
                    f"<b>結構根源：</b> {html_lib.escape(l2)}",
                    f"<b>對照思考筆記：</b> 請將目前程式碼與你的步驟規劃（<code>{html_lib.escape(think_step or task['simple_rule'])}</code>）逐行比對。",
                ]
                closing = (
                    f"若你逐行手動追蹤 <code>{html_lib.escape(fn_name)}{html_lib.escape(str(edge_case))}</code> 在到達 "
                    f"<code>return</code> 前的變化，變數狀態是在哪一行開始偏離預期的？"
                )
            elif has_todo_or_pass:
                intro = (
                    f"透過 <b>{html_lib.escape(mode_lens)}</b> 檢視，你的檔案 <code>{html_lib.escape(task['filename'])}</code> "
                    f"在 <code>{html_lib.escape(fn_name)}</code> 內仍保留初始佔位符（<code>TODO</code> 或 <code>pass</code>）。"
                )
                bullets = [
                    f"<b>已界定輸入：</b> <code>{html_lib.escape(think_inputs or task['simulated_peer']['inputs'])}</code>。",
                    f"<b>目標轉移規則：</b> 嘗試將 <code>{html_lib.escape(task['simple_rule'])}</code> 轉寫為 Python 控制流。",
                    f"<b>邊界提醒：</b> {html_lib.escape(task['watch_out'])}",
                ]
                closing = genai_ctx["checkin_question"]
            else:
                intro = (
                    f"透過 <b>{html_lib.escape(mode_lens)}</b> 檢視，你在 <code>{html_lib.escape(task['filename'])}</code> "
                    f"中已為 <code>{html_lib.escape(fn_name)}</code> 撰寫執行路徑"
                    f"（{'已包含 return 語句' if has_return else '但仍缺少明確的 return 返回語句'}）。"
                )
                bullets = [
                    f"<b>規則核對：</b> 確認狀態更新是否符合 <code>{html_lib.escape(task['simple_rule'])}</code>。",
                    f"<b>邊界核對：</b> {html_lib.escape(task['watch_out'])}",
                    f"<b>終止條件：</b> 檢查結束條件是否與你的思考筆記一致（<code>{html_lib.escape(think_stop or task['simulated_peer']['stopping_condition'])}</code>）。",
                ]
                closing = genai_ctx["checkin_question"]
        elif is_boundary:
            intro = (
                f"透過 <b>{html_lib.escape(mode_lens)}</b> 分析，<b>{html_lib.escape(task['short_title'])}</b> 中的邊界輸入"
                f"最容易暴露數學符號與 Python 執行期行為之間的落差："
            )
            bullets = [
                f"<b><code>{html_lib.escape(fn_name)}</code> 關鍵邊界測試：</b> 請務必手算 <code>{html_lib.escape(fn_name)}{html_lib.escape(str(edge_case))}</code> 與 <code>{html_lib.escape(fn_name)}{html_lib.escape(str(edge_case_2))}</code>。",
                f"<b>本題核心陷阱：</b> {html_lib.escape(task['watch_out'])}",
                f"<b>重點關注：</b> 特別留意{html_lib.escape(genai_ctx['edge_focus'])}。",
            ]
            closing = (
                f"你目前在 <code>{html_lib.escape(task['filename'])}</code> 的程式碼，在輸入 "
                f"<code>{html_lib.escape(fn_name)}{html_lib.escape(str(edge_case))}</code> 時會返回什麼結果？"
            )
        else:
            hints = genai_ctx["hints"]
            hint_idx = st.session_state.cat_hint_cursor.get(tid, 0) % len(hints)
            st.session_state.cat_hint_cursor[tid] = hint_idx + 1
            intro = (
                f"透過 <b>{html_lib.escape(mode_lens)}</b>，以下為 <b>{html_lib.escape(task['short_title'])}</b>"
                f"（<code>{html_lib.escape(fn_name)}</code>）提供一條不劇透完整程式碼的 ZPD 蘇格拉底線索："
            )
            bullets = [
                f"<b>蘇格拉底線索（{hint_idx + 1}/{len(hints)}）：</b> {html_lib.escape(hints[hint_idx])}",
                f"<b>白話步驟規則：</b> <code>{html_lib.escape(task['simple_rule'])}</code>",
                f"<b>注意事項：</b> {html_lib.escape(task['watch_out'])}",
            ]
            closing = (
                f"若套用這條線索手動追蹤 <code>{html_lib.escape(fn_name)}{html_lib.escape(str(pub_case))}</code>，"
                f"最終抵達 <code>return</code> 的數值會是多少？"
            )

        scope_note = (
            f"上下文已鎖定：{task['short_title']}（{task['filename']}）· 模式：{mode}（{role_lbl}視角）· "
            f"僅在瀏覽器 RAM 中讀取目前任務規格、思考筆記與即時編輯器內容，蘇格拉底防劇透已開啟。"
        )
    else:
        if "ChatGPT" in mode:
            mode_lens = "ChatGPT Logic Mode (5.4) — conceptual decomposition & mathematical invariant alignment"
        elif "Gemini" in mode:
            mode_lens = "Gemini Debug Mode (3.1 Pro) — runtime state tracing & Production Halting Point isolation"
        else:
            mode_lens = "Auditor Third-Eye Mode — independent verification against boundary counterexamples"

        if is_diagnose:
            if feedback and feedback.get("callout"):
                l1, l2 = feedback["callout"]
                intro = (
                    f"Using <b>{html_lib.escape(mode_lens)}</b> for <b>{html_lib.escape(task['short_title'])}</b> "
                    f"(supporting your <b>{html_lib.escape(role)}</b> role), your last RAM run surfaced a specific "
                    f"Logic-Syntax Gap in <code>{html_lib.escape(fn_name)}</code>."
                )
                bullets = [
                    f"<b>Diagnostic signal:</b> {html_lib.escape(l1)}",
                    f"<b>Structural root cause:</b> {html_lib.escape(l2)}",
                    f"<b>Think-plan alignment:</b> Compare your code against your Think step rule (<code>{html_lib.escape(think_step or task['simple_rule'])}</code>).",
                ]
                closing = (
                    f"If you trace <code>{html_lib.escape(fn_name)}{html_lib.escape(str(edge_case))}</code> line by line "
                    f"before hitting <code>return</code>, where does the variable state diverge?"
                )
            elif has_todo_or_pass:
                intro = (
                    f"Using <b>{html_lib.escape(mode_lens)}</b>, your live file <code>{html_lib.escape(task['filename'])}</code> "
                    f"still contains starter placeholders inside <code>{html_lib.escape(fn_name)}</code>."
                )
                bullets = [
                    f"<b>Inputs scoped:</b> <code>{html_lib.escape(think_inputs or task['simulated_peer']['inputs'])}</code>.",
                    f"<b>Target transition rule:</b> Translate <code>{html_lib.escape(task['simple_rule'])}</code> into Python control flow.",
                    f"<b>Boundary reminder:</b> {html_lib.escape(task['watch_out'])}",
                ]
                closing = genai_ctx["checkin_question"]
            else:
                intro = (
                    f"Using <b>{html_lib.escape(mode_lens)}</b>, your current draft in <code>{html_lib.escape(task['filename'])}</code> "
                    f"implements an execution path for <code>{html_lib.escape(fn_name)}</code> "
                    f"({'with a return statement' if has_return else 'but still needs an explicit return statement'})."
                )
                bullets = [
                    f"<b>Rule check:</b> Verify your state update matches <code>{html_lib.escape(task['simple_rule'])}</code>.",
                    f"<b>Boundary check:</b> {html_lib.escape(task['watch_out'])}",
                    f"<b>Stopping condition:</b> Confirm your exit condition matches your Think note (<code>{html_lib.escape(think_stop or task['simulated_peer']['stopping_condition'])}</code>).",
                ]
                closing = genai_ctx["checkin_question"]
        elif is_boundary:
            intro = (
                f"Using <b>{html_lib.escape(mode_lens)}</b>, boundary inputs in <b>{html_lib.escape(task['short_title'])}</b> "
                f"are where mathematical notation and Python runtime behavior most frequently diverge."
            )
            bullets = [
                f"<b>Critical edge cases for <code>{html_lib.escape(fn_name)}</code>:</b> Test both <code>{html_lib.escape(fn_name)}{html_lib.escape(str(edge_case))}</code> and <code>{html_lib.escape(fn_name)}{html_lib.escape(str(edge_case_2))}</code>.",
                f"<b>Task-specific pitfall:</b> {html_lib.escape(task['watch_out'])}",
                f"<b>Focus area:</b> Pay special attention {html_lib.escape(genai_ctx['edge_focus'])}.",
            ]
            closing = (
                f"What does your current code in <code>{html_lib.escape(task['filename'])}</code> return on "
                f"<code>{html_lib.escape(fn_name)}{html_lib.escape(str(edge_case))}</code>?"
            )
        else:
            hints = genai_ctx["hints"]
            hint_idx = st.session_state.cat_hint_cursor.get(tid, 0) % len(hints)
            st.session_state.cat_hint_cursor[tid] = hint_idx + 1
            intro = (
                f"Using <b>{html_lib.escape(mode_lens)}</b>, here is a ZPD cognitive clue for "
                f"<b>{html_lib.escape(task['short_title'])}</b> (<code>{html_lib.escape(fn_name)}</code>) without revealing full code:"
            )
            bullets = [
                f"<b>Socratic clue ({hint_idx + 1}/{len(hints)}):</b> {html_lib.escape(hints[hint_idx])}",
                f"<b>Plain-English step rule:</b> <code>{html_lib.escape(task['simple_rule'])}</code>",
                f"<b>Watch out for:</b> {html_lib.escape(task['watch_out'])}",
            ]
            closing = (
                f"If you hand-trace <code>{html_lib.escape(fn_name)}{html_lib.escape(str(pub_case))}</code> using that clue, "
                f"what value reaches your <code>return</code> line?"
            )

        scope_note = (
            f"Scoped to {task['short_title']} ({task['filename']}) via {mode} ({role} lens) · "
            f"Read active task spec, Think notes, and live editor buffer in RAM with Socratic guard ON."
        )

    bullet_html = "".join(f"<li>{b}</li>" for b in bullets)
    body_html = (
        f"<p style='margin:0 0 0.55rem 0;'>{intro}</p>"
        f"<ul style='margin:0 0 0.55rem 1.15rem; padding:0;'>{bullet_html}</ul>"
        f"<p style='margin:0;'>{closing}</p>"
    )
    plain_copy = (
        f"{re.sub('<[^<]+?>', '', intro)}\n"
        + "\n".join(f"- {re.sub('<[^<]+?>', '', b)}" for b in bullets)
        + f"\n{re.sub('<[^<]+?>', '', closing)}"
    )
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
# SESSION STATE MANAGEMENT (100% VOLATILE RAM, PER-TASK ISOLATION)
# =========================================================
def init_session_state() -> None:
    defaults: Dict[str, Any] = {
        "lang": "en",
        "show_overview": True,
        "stage": WORKFLOW_STAGES[0],
        "view_mode": "Student",
        "active_role": "Algorithm Designer",
        "selected_task_id": TASK_ORDER[0],
        "code_buffers": {tid: TASK_CONFIG[tid]["starter_code"] for tid in TASK_ORDER},
        "ace_rev": {tid: 0 for tid in TASK_ORDER},
        "task_feedback": {},
        "completed_tasks": [],
        # Think stage structured inputs & GenAI unlock gate (isolated per task)
        "think_inputs": {tid: "" for tid in TASK_ORDER},
        "think_step": {tid: "" for tid in TASK_ORDER},
        "think_stop": {tid: "" for tid in TASK_ORDER},
        "think_submitted": {tid: False for tid in TASK_ORDER},
        "srl_contract_ack": False,
        "think_timer_start": None,
        # Standing Orange Cat AI Agent / AI Studio state (isolated per task)
        "cat_agent_open": False,
        "agent_mode_idx": 0,
        "cat_responses": {tid: [] for tid in TASK_ORDER},
        "cat_hint_cursor": {tid: 0 for tid in TASK_ORDER},
        "cat_is_thinking": {tid: False for tid in TASK_ORDER},
        "cat_pending_prompt": {tid: "" for tid in TASK_ORDER},
        "cat_show_scope": {tid: False for tid in TASK_ORDER},
        "cat_copied_notice": {tid: False for tid in TASK_ORDER},
        # Audit & Reflect state (isolated per task)
        "audit_checks_by_task": {
            tid: {"check_1": False, "check_2": False, "check_3": False} for tid in TASK_ORDER
        },
        "audit_verified_line_by_task": {tid: 1 for tid in TASK_ORDER},
        "reflect_habit": {tid: "" for tid in TASK_ORDER},
        # Instructor view simulated controls (RAM-only)
        "sim_lock_pair": False,
        "sim_lock_genai": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_ram_session() -> None:
    current_lang = st.session_state.get("lang", "en")
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_session_state()
    st.session_state.lang = current_lang


# =========================================================
# GLOBAL HIGH-CONTRAST THEME CSS + UNIFIED TECH TITLE + SUBTLE MATH WATERMARK
# =========================================================
def inject_global_styles() -> None:
    bg_uri = _build_math_wallpaper_uri()
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&family=Noto+Sans+TC:wght@400;500;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}

        /* =========================================================
           1. FULL-APP SUBTLE MATH WATERMARK BACKGROUND (SOFT & HARMONIOUS)
           ========================================================= */
        .stApp,
        [data-testid="stAppViewContainer"] {{
            background-color: #070b15 !important;
            background-image:
                linear-gradient(180deg, rgba(7, 11, 21, 0.58) 0%, rgba(10, 16, 30, 0.62) 55%, rgba(7, 11, 21, 0.66) 100%),
                url('{bg_uri}') !important;
            background-size: cover !important;
            background-position: center center !important;
            background-attachment: fixed !important;
            background-repeat: no-repeat !important;
            color: #f8fafc !important;
            font-family: "Plus Jakarta Sans", "Noto Sans TC", "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
        }}
        [data-testid="stHeader"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"],
        section.main {{
            background: transparent !important;
            background-color: transparent !important;
        }}
        .block-container {{
            padding-top: 2.9rem !important;
            padding-bottom: 1.5rem !important;
            max-width: 1440px !important;
            background: transparent !important;
        }}

        [data-testid="stAppViewContainer"] .stMarkdown p,
        [data-testid="stAppViewContainer"] .stMarkdown li,
        [data-testid="stAppViewContainer"] .stMarkdown h1,
        [data-testid="stAppViewContainer"] .stMarkdown h2,
        [data-testid="stAppViewContainer"] .stMarkdown h3,
        [data-testid="stAppViewContainer"] .stMarkdown h4,
        [data-testid="stAppViewContainer"] label,
        [data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"] p,
        [data-testid="stAppViewContainer"] [data-testid="stCheckbox"] label span,
        [data-testid="stAppViewContainer"] [data-testid="stRadio"] label span {{
            color: #f8fafc !important;
            font-size: 1rem;
            line-height: 1.6;
        }}
        [data-testid="stAppViewContainer"] .stCaption,
        [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] p {{
            color: #e2e8f0 !important;
            font-size: 0.9rem !important;
            line-height: 1.5 !important;
        }}
        [data-testid="stAppViewContainer"] p code,
        [data-testid="stAppViewContainer"] li code {{
            background-color: #1e293b !important;
            color: #7dd3fc !important;
            border: 1px solid #334155 !important;
            padding: 0.12rem 0.38rem !important;
            border-radius: 5px !important;
            font-family: "JetBrains Mono", monospace !important;
            font-size: 0.85rem !important;
        }}

        /* Top Zero-Data Ethics Status Bar */
        .ethics-top-bar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            padding: 0.55rem 1.1rem;
            border-radius: 999px;
            background: rgba(6, 78, 59, 0.88) !important;
            border: 1px solid #34d399 !important;
            color: #ecfdf5 !important;
            font-size: 0.84rem;
            font-weight: 700;
            margin-bottom: 0.85rem;
            backdrop-filter: blur(8px);
        }}
        .ethics-top-bar span {{
            color: #ecfdf5 !important;
        }}
        .ethics-pill {{
            padding: 0.18rem 0.7rem;
            border-radius: 999px;
            background: #022c22 !important;
            border: 1px solid #6ee7b7 !important;
            color: #a7f3d0 !important;
            font-size: 0.73rem;
            font-weight: 800;
            letter-spacing: 0.04em;
        }}

        /* =========================================================
           UNIFIED FUTURISTIC TECH BRAND TITLE (FIG. 1 FIX)
           ========================================================= */
        .lab-main-title {{
            font-family: "Plus Jakarta Sans", "Noto Sans TC", "Inter", sans-serif !important;
            font-size: clamp(2.65rem, 3.8vw, 3.35rem) !important;
            font-weight: 800 !important;
            margin: 0 0 0.25rem 0 !important;
            line-height: 1.08 !important;
            letter-spacing: -0.025em !important;
            background: linear-gradient(92deg, #f8fafc 0%, #bae6fd 34%, #38bdf8 68%, #22d3ee 100%) !important;
            -webkit-background-clip: text !important;
            background-clip: text !important;
            -webkit-text-fill-color: transparent !important;
            color: transparent !important;
            filter: drop-shadow(0 0 18px rgba(56, 189, 248, 0.35)) drop-shadow(0 3px 10px rgba(2, 6, 23, 0.92));
            display: inline-block;
        }}
        .lab-sub-caption {{
            font-size: 1.02rem;
            font-weight: 600;
            color: #e2e8f0 !important;
            margin: 0;
            line-height: 1.5;
            text-shadow: 0 2px 12px rgba(2, 6, 23, 0.95);
        }}
        .proto-badge {{
            display: inline-block;
            padding: 0.28rem 0.82rem;
            border-radius: 999px;
            background: rgba(15, 23, 42, 0.86) !important;
            border: 1.5px solid #38bdf8 !important;
            color: #bae6fd !important;
            font-size: 0.76rem;
            font-weight: 800;
            letter-spacing: 0.04em;
            backdrop-filter: blur(6px);
        }}

        /* =========================================================
           ULTRA-CLEAR 15-SECOND HOME / OVERVIEW HERO & CARDS
           ========================================================= */
        .b44-fast-hero {{
            background: linear-gradient(145deg, rgba(14, 21, 38, 0.82) 0%, rgba(10, 15, 29, 0.86) 100%);
            border: 1.5px solid #3b5278;
            border-radius: 22px;
            padding: 1.55rem 1.8rem;
            margin-bottom: 1.05rem;
            box-shadow: 0 20px 46px rgba(2, 6, 23, 0.65);
            backdrop-filter: blur(8px);
        }}
        .b44-eyebrow {{
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.78rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            color: #7dd3fc !important;
            margin-bottom: 0.35rem;
            text-shadow: 0 2px 10px rgba(2, 6, 23, 0.98);
        }}
        .b44-hero-headline {{
            font-size: clamp(1.8rem, 2.6vw, 2.3rem) !important;
            font-weight: 800 !important;
            color: #ffffff !important;
            letter-spacing: -0.02em;
            line-height: 1.18;
            margin: 0 0 0.55rem 0;
        }}
        .b44-hero-one-liner {{
            font-size: 1.06rem;
            color: #f1f5f9 !important;
            line-height: 1.58;
            margin: 0 0 0.85rem 0;
            max-width: 960px;
        }}
        .b44-quick-pills {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }}
        .b44-qpill {{
            padding: 0.28rem 0.75rem;
            border-radius: 999px;
            background: rgba(23, 37, 84, 0.88);
            border: 1px solid #3b82f6;
            color: #dbeafe !important;
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.78rem;
            font-weight: 700;
        }}

        /* OVERSIZED HERO TRANSITION BUTTON */
        .hero-cta-zone .stButton > button[kind="primary"] {{
            min-height: 4.35rem !important;
            font-size: 1.32rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.01em !important;
            border-radius: 16px !important;
            background: linear-gradient(90deg, #2563eb 0%, #4f46e5 50%, #06b6d4 100%) !important;
            border: 2px solid #93c5fd !important;
            color: #ffffff !important;
            box-shadow: 0 12px 32px rgba(37, 99, 235, 0.55), 0 0 0 3px rgba(59, 130, 246, 0.18) !important;
        }}
        .hero-cta-zone .stButton > button[kind="primary"]:hover {{
            transform: translateY(-3px) scale(1.015) !important;
            background: linear-gradient(90deg, #1d4ed8 0%, #4338ca 50%, #0891b2 100%) !important;
            border-color: #ffffff !important;
            box-shadow: 0 16px 38px rgba(6, 182, 212, 0.6) !important;
        }}

        .b44-section-title {{
            font-size: clamp(1.5rem, 2.15vw, 1.9rem) !important;
            font-weight: 800 !important;
            color: #ffffff !important;
            letter-spacing: -0.02em;
            line-height: 1.2;
            margin: 0 0 0.35rem 0;
            text-shadow: 0 2px 16px rgba(2, 6, 23, 0.98), 0 1px 3px rgba(0, 0, 0, 0.95);
        }}
        .b44-section-sub {{
            font-size: 1rem;
            font-weight: 600;
            color: #f8fafc !important;
            line-height: 1.55;
            margin: 0;
            text-shadow: 0 2px 14px rgba(2, 6, 23, 0.98), 0 1px 3px rgba(0, 0, 0, 0.95);
        }}
        .b44-move-card {{
            background: rgba(15, 22, 37, 0.82) !important;
            border: 1.5px solid #3b5278 !important;
            border-radius: 16px;
            padding: 1.25rem 1.3rem;
            height: 100%;
            box-shadow: 0 10px 26px rgba(2, 6, 23, 0.55);
            transition: transform 0.2s ease, border-color 0.2s ease;
            backdrop-filter: blur(8px);
        }}
        .b44-move-card:hover {{
            transform: translateY(-2px);
            border-color: #60a5fa !important;
        }}
        .b44-move-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.85rem;
        }}
        .b44-move-icon {{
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
        }}
        .b44-move-step {{
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.78rem;
            font-weight: 800;
            letter-spacing: 0.04em;
            color: #7dd3fc !important;
        }}
        .b44-move-heading {{
            font-size: 1.18rem;
            font-weight: 800;
            color: #ffffff !important;
            margin-bottom: 0.4rem;
        }}
        .b44-move-body {{
            font-size: 0.97rem;
            color: #f1f5f9 !important;
            line-height: 1.55;
        }}
        .b44-chip-strip {{
            background: rgba(14, 20, 34, 0.82) !important;
            border: 1px solid #334666 !important;
            border-radius: 16px;
            padding: 0.95rem 1.2rem;
            margin: 0.95rem 0 0.5rem 0;
            backdrop-filter: blur(8px);
        }}
        .b44-chip-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 0.55rem;
        }}
        .b44-chip {{
            display: inline-block;
            padding: 0.28rem 0.72rem;
            border-radius: 999px;
            background: rgba(23, 32, 51, 0.9) !important;
            border: 1px solid #3b4b66 !important;
            color: #f1f5f9 !important;
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.8rem;
            font-weight: 600;
            margin: 0.2rem 0.35rem 0.2rem 0;
        }}

        /* =========================================================
           TOP 5-STAGE RAIL (LARGE, VIVID, FULL LABELS)
           ========================================================= */
        .stage-rail-wrap {{
            background: rgba(15, 22, 37, 0.84) !important;
            border: 1.5px solid #3b5278 !important;
            border-radius: 18px;
            padding: 0.7rem 0.9rem;
            margin-bottom: 0.9rem;
            box-shadow: 0 12px 28px rgba(2, 6, 23, 0.55);
            backdrop-filter: blur(8px);
        }}
        .rail-helper-label {{
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.04em;
            color: #7dd3fc !important;
            margin-bottom: 0.28rem;
        }}
        .stage-rail-wrap .stButton > button {{
            min-height: 3.35rem !important;
            padding: 0.55rem 0.45rem !important;
            font-size: 0.98rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.01em !important;
            white-space: nowrap !important;
            border-radius: 14px !important;
        }}
        .stage-rail-wrap .stButton > button[kind="secondary"] {{
            background: linear-gradient(180deg, #1e293b 0%, #172033 100%) !important;
            border: 2px solid #4f6488 !important;
            color: #f8fafc !important;
        }}
        .stage-rail-wrap .stButton > button[kind="secondary"]:hover {{
            background: linear-gradient(180deg, #27364f 0%, #1e293b 100%) !important;
            border-color: #67e8f9 !important;
            color: #ffffff !important;
            box-shadow: 0 8px 20px rgba(56, 189, 248, 0.3) !important;
        }}
        .stage-rail-wrap .stButton > button[kind="primary"] {{
            background: linear-gradient(90deg, #2563eb 0%, #4f46e5 52%, #06b6d4 100%) !important;
            border: 2px solid #bae6fd !important;
            color: #ffffff !important;
            box-shadow: 0 8px 24px rgba(37, 99, 235, 0.6) !important;
        }}

        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: rgba(15, 22, 37, 0.85) !important;
            border: 1px solid #3b5278 !important;
            border-radius: 16px !important;
            backdrop-filter: blur(8px);
        }}

        /* =========================================================
           2. DARK CALLOUT BOXES ON MAIN CANVAS (#0f172a -> #f8fafc)
           ========================================================= */
        [data-testid="stAppViewContainer"] .rule-callout-navy {{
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
        }}
        [data-testid="stAppViewContainer"] .rule-callout-navy p,
        [data-testid="stAppViewContainer"] .rule-callout-navy span,
        [data-testid="stAppViewContainer"] .rule-callout-navy div {{
            color: #f8fafc !important;
        }}
        [data-testid="stAppViewContainer"] .rule-callout-navy b {{
            color: #7dd3fc !important;
        }}
        [data-testid="stAppViewContainer"] .rule-callout-navy code {{
            background: #1e293b !important;
            color: #e0f2fe !important;
            border: 1px solid #475569 !important;
            padding: 0.14rem 0.42rem !important;
            border-radius: 6px !important;
            font-family: "JetBrains Mono", monospace !important;
            font-size: 0.84rem !important;
        }}

        /* =========================================================
           3. LIGHT CARDS & TABLES (#ffffff / #fffbeb -> HIGH-CONTRAST #0f172a / #78350f)
           ========================================================= */
        [data-testid="stAppViewContainer"] .scaffold-card {{
            background: #ffffff !important;
            color: #0f172a !important;
            border: 1.5px solid #cbd5e1 !important;
            border-radius: 14px !important;
            padding: 0.95rem 1.1rem !important;
            margin-bottom: 0.7rem !important;
            box-shadow: 0 6px 16px rgba(2, 6, 23, 0.28) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
        }}
        [data-testid="stAppViewContainer"] .scaffold-card p,
        [data-testid="stAppViewContainer"] .scaffold-card div,
        [data-testid="stAppViewContainer"] .scaffold-card span:not(.mismatch-tag),
        [data-testid="stAppViewContainer"] .scaffold-card li {{
            color: #111827 !important;
            line-height: 1.55 !important;
            font-weight: 500 !important;
        }}
        [data-testid="stAppViewContainer"] .scaffold-card b,
        [data-testid="stAppViewContainer"] .scaffold-card strong {{
            color: #0f172a !important;
            font-weight: 800 !important;
        }}
        [data-testid="stAppViewContainer"] .scaffold-card code {{
            background: #f1f5f9 !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            padding: 0.1rem 0.34rem !important;
            border-radius: 4px !important;
            font-family: "JetBrains Mono", monospace !important;
        }}
        [data-testid="stAppViewContainer"] .scaffold-card:hover {{
            transform: translateY(-2px);
            border-color: #60a5fa !important;
            box-shadow: 0 10px 22px rgba(59, 130, 246, 0.24) !important;
        }}

        [data-testid="stAppViewContainer"] .scaffold-card-amber {{
            background: #fffbeb !important;
            color: #78350f !important;
            border: 1.5px solid #f59e0b !important;
            border-left: 5px solid #d97706 !important;
            border-radius: 14px !important;
            padding: 0.9rem 1.05rem !important;
            margin-bottom: 0.7rem !important;
            box-shadow: 0 6px 16px rgba(2, 6, 23, 0.25) !important;
        }}
        [data-testid="stAppViewContainer"] .scaffold-card-amber p,
        [data-testid="stAppViewContainer"] .scaffold-card-amber div,
        [data-testid="stAppViewContainer"] .scaffold-card-amber span {{
            color: #78350f !important;
            line-height: 1.55 !important;
            font-weight: 600 !important;
        }}
        [data-testid="stAppViewContainer"] .scaffold-card-amber b,
        [data-testid="stAppViewContainer"] .scaffold-card-amber strong {{
            color: #451a03 !important;
            font-weight: 800 !important;
        }}

        [data-testid="stAppViewContainer"] .mismatch-tag {{
            display: inline-block;
            padding: 0.18rem 0.62rem;
            border-radius: 999px;
            background: #fef3c7 !important;
            border: 1px solid #f59e0b !important;
            color: #78350f !important;
            font-size: 0.75rem !important;
            font-weight: 800 !important;
            margin-right: 0.35rem;
            margin-top: 0.28rem;
        }}

        /* Light Tables -> Dark Text */
        table, [data-testid="stTable"] table {{
            width: 100% !important;
            background-color: #ffffff !important;
            color: #0f172a !important;
            border-collapse: collapse !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 10px !important;
            overflow: hidden !important;
        }}
        th, [data-testid="stTable"] th {{
            background-color: #e2e8f0 !important;
            color: #0f172a !important;
            font-weight: 800 !important;
            border: 1px solid #cbd5e1 !important;
            padding: 0.48rem 0.7rem !important;
            text-align: left !important;
        }}
        td, [data-testid="stTable"] td {{
            background-color: #ffffff !important;
            color: #111827 !important;
            border: 1px solid #e2e8f0 !important;
            padding: 0.48rem 0.7rem !important;
        }}

        /* =========================================================
           4. DARK EXPANDERS (#0f172a / #111827 -> #f8fafc LIGHT TEXT)
           ========================================================= */
        [data-testid="stExpander"],
        [data-testid="stExpander"] details {{
            background-color: #0f172a !important;
            border: 1px solid #334155 !important;
            border-radius: 12px !important;
            color: #f8fafc !important;
        }}
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] details > summary {{
            background-color: #111827 !important;
            color: #f8fafc !important;
            font-weight: 700 !important;
            border-radius: 12px !important;
        }}
        [data-testid="stExpander"] summary:hover,
        [data-testid="stExpander"] details > summary:hover {{
            background-color: #1e293b !important;
            color: #ffffff !important;
        }}
        [data-testid="stExpander"] summary p,
        [data-testid="stExpander"] summary span,
        [data-testid="stExpander"] summary svg {{
            color: #f8fafc !important;
            fill: #f8fafc !important;
        }}
        [data-testid="stExpander"] details > div,
        [data-testid="stExpanderDetails"] {{
            background-color: #0f172a !important;
            color: #f8fafc !important;
            border-top: 1px solid #334155 !important;
        }}
        [data-testid="stExpander"] p,
        [data-testid="stExpander"] li,
        [data-testid="stExpander"] span,
        [data-testid="stExpander"] strong,
        [data-testid="stExpander"] b,
        [data-testid="stExpander"] [data-testid="stCaptionContainer"] p {{
            color: #e5e7eb !important;
            font-size: 0.94rem !important;
            line-height: 1.58 !important;
        }}
        [data-testid="stExpander"] code {{
            background-color: #1e293b !important;
            color: #7dd3fc !important;
            border: 1px solid #334155 !important;
        }}
        [data-testid="stExpander"] .katex,
        [data-testid="stExpander"] .katex * {{
            color: #f8fafc !important;
        }}

        /* =========================================================
           5. DARK CODE BLOCKS (st.code / pre) EVERYWHERE (#111827 -> #f8fafc)
           ========================================================= */
        [data-testid="stCode"],
        [data-testid="stCodeBlock"],
        pre {{
            background-color: #111827 !important;
            color: #f8fafc !important;
            border: 1px solid #334155 !important;
            border-radius: 10px !important;
        }}
        [data-testid="stCode"] pre,
        [data-testid="stCode"] code,
        [data-testid="stCode"] span,
        [data-testid="stCodeBlock"] pre,
        [data-testid="stCodeBlock"] code,
        [data-testid="stCodeBlock"] span,
        pre code,
        pre span {{
            background-color: transparent !important;
            color: #f8fafc !important;
            font-family: "JetBrains Mono", "Fira Code", Consolas, monospace !important;
        }}

        /* =========================================================
           6. LIGHT POPOVER DRAWER (#ffffff -> #0f172a DARK TEXT + HIGH-CONTRAST BUTTON)
           ========================================================= */
        [data-testid="stPopoverBody"] {{
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
        }}
        [data-testid="stPopoverBody"] p,
        [data-testid="stPopoverBody"] h4,
        [data-testid="stPopoverBody"] span,
        [data-testid="stPopoverBody"] strong,
        [data-testid="stPopoverBody"] [data-testid="stCaptionContainer"] p {{
            color: #0f172a !important;
        }}
        [data-testid="stPopoverBody"] .katex,
        [data-testid="stPopoverBody"] .katex * {{
            color: #0f172a !important;
        }}
        [data-testid="stPopoverBody"] pre,
        [data-testid="stPopoverBody"] pre code,
        [data-testid="stPopoverBody"] pre span {{
            background-color: #111827 !important;
            color: #f8fafc !important;
        }}
        [data-testid="stPopoverBody"] .stButton > button {{
            min-height: 2.85rem !important;
            font-size: 0.96rem !important;
            background: linear-gradient(90deg, #1d4ed8 0%, #2563eb 100%) !important;
            color: #ffffff !important;
            border: 1.5px solid #1e40af !important;
        }}
        [data-testid="stPopoverBody"] .stButton > button p,
        [data-testid="stPopoverBody"] .stButton > button span {{
            color: #ffffff !important;
        }}
        [data-testid="stPopoverBody"] .stButton > button:hover {{
            background: linear-gradient(90deg, #1e40af 0%, #1d4ed8 100%) !important;
            color: #ffffff !important;
        }}
        [data-testid="stPopoverBody"] [data-testid="stExpander"] summary,
        [data-testid="stPopoverBody"] [data-testid="stExpander"] summary p,
        [data-testid="stPopoverBody"] [data-testid="stExpander"] summary span,
        [data-testid="stPopoverBody"] [data-testid="stExpander"] details > div p,
        [data-testid="stPopoverBody"] [data-testid="stExpander"] details > div span {{
            color: #f8fafc !important;
        }}

        /* =========================================================
           7. MODAL DIALOG (#ffffff LIGHT SURFACE + #111827 DARK CODE/PROMPT)
           ========================================================= */
        [data-testid="stDialog"] [role="dialog"],
        div[role="dialog"] {{
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            box-shadow: 0 24px 56px rgba(2, 6, 23, 0.55) !important;
        }}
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
        div[role="dialog"] strong {{
            color: #0f172a !important;
        }}
        [data-testid="stDialog"] [data-testid="stCaptionContainer"] p,
        div[role="dialog"] [data-testid="stCaptionContainer"] p {{
            color: #334155 !important;
            font-weight: 700 !important;
        }}
        [data-testid="stDialog"] p code,
        [data-testid="stDialog"] li code,
        div[role="dialog"] p code {{
            background-color: #f1f5f9 !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            padding: 0.1rem 0.38rem !important;
            border-radius: 5px !important;
            font-family: "JetBrains Mono", monospace !important;
            font-size: 0.84rem !important;
        }}
        .dialog-math-box {{
            background-color: #f8fafc !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 10px !important;
            padding: 0.75rem 0.9rem !important;
            color: #0f172a !important;
            margin-top: 0.25rem !important;
        }}
        [data-testid="stDialog"] .katex,
        [data-testid="stDialog"] .katex *,
        div[role="dialog"] .katex,
        div[role="dialog"] .katex * {{
            color: #0f172a !important;
        }}
        [data-testid="stDialog"] [data-testid="stCode"],
        [data-testid="stDialog"] pre,
        div[role="dialog"] [data-testid="stCode"],
        div[role="dialog"] pre {{
            background-color: #111827 !important;
            color: #f8fafc !important;
            border: 1px solid #334155 !important;
            border-radius: 10px !important;
            padding: 0.75rem 0.9rem !important;
            font-family: "JetBrains Mono", "Fira Code", Consolas, monospace !important;
        }}
        [data-testid="stDialog"] pre code,
        [data-testid="stDialog"] pre span,
        div[role="dialog"] pre code,
        div[role="dialog"] pre span {{
            background-color: transparent !important;
            color: #f8fafc !important;
            font-family: "JetBrains Mono", "Fira Code", Consolas, monospace !important;
            font-size: 0.83rem !important;
            line-height: 1.5 !important;
        }}
        .dialog-prompt-box {{
            background-color: #0f172a !important;
            border: 1px solid #334155 !important;
            border-left: 4px solid #38bdf8 !important;
            border-radius: 10px !important;
            padding: 0.85rem 1rem !important;
            margin-top: 0.75rem !important;
            color: #f8fafc !important;
            font-size: 0.9rem !important;
            line-height: 1.5 !important;
        }}
        .dialog-prompt-box p,
        .dialog-prompt-box span,
        .dialog-prompt-box div {{
            color: #f8fafc !important;
        }}
        .dialog-prompt-box b,
        .dialog-prompt-box strong {{
            color: #7dd3fc !important;
        }}
        .dialog-prompt-box code {{
            background-color: #1e293b !important;
            color: #e0f2fe !important;
            border: 1px solid #475569 !important;
            padding: 0.1rem 0.36rem !important;
            border-radius: 5px !important;
            font-family: "JetBrains Mono", monospace !important;
        }}
        [data-testid="stDialog"] button,
        div[role="dialog"] button {{
            background-color: #f1f5f9 !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
        }}
        [data-testid="stDialog"] button svg,
        div[role="dialog"] button svg {{
            color: #0f172a !important;
            fill: #0f172a !important;
        }}
        [data-testid="stDialog"] button:hover,
        div[role="dialog"] button:hover {{
            background-color: #e2e8f0 !important;
            color: #0f172a !important;
            border-color: #94a3b8 !important;
        }}

        /* =========================================================
           8. LIGHT ALERTS, INPUTS & SELECTBOXES (#ffffff -> #0f172a)
           ========================================================= */
        [data-testid="stAlert"] {{
            background-color: #f8fafc !important;
            border: 1px solid #93c5fd !important;
        }}
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] code {{
            color: #0f172a !important;
        }}

        input,
        textarea,
        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea,
        [data-baseweb="select"] > div {{
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #94a3b8 !important;
        }}
        [data-baseweb="select"] span,
        [data-baseweb="select"] div,
        [data-baseweb="select"] svg {{
            color: #0f172a !important;
            fill: #0f172a !important;
        }}
        input::placeholder,
        textarea::placeholder {{
            color: #64748b !important;
            opacity: 1 !important;
        }}
        ul[role="listbox"],
        ul[role="listbox"] li,
        ul[role="listbox"] span {{
            background-color: #ffffff !important;
            color: #0f172a !important;
        }}
        ul[role="listbox"] li:hover {{
            background-color: #e2e8f0 !important;
            color: #0f172a !important;
        }}

        /* =========================================================
           9. ALL MAIN APP BUTTONS (ENLARGED, VIVID & HIGH-CONTRAST)
           ========================================================= */
        .stButton > button,
        [data-testid="stExpander"] .stButton > button,
        [data-testid="stPopover"] > button,
        [data-testid="stFormSubmitButton"] > button {{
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
        }}
        .stButton > button p,
        .stButton > button span,
        [data-testid="stExpander"] .stButton > button p,
        [data-testid="stExpander"] .stButton > button span,
        [data-testid="stPopover"] > button p,
        [data-testid="stPopover"] > button span,
        [data-testid="stFormSubmitButton"] > button p,
        [data-testid="stFormSubmitButton"] > button span {{
            color: #ffffff !important;
            font-size: 1.02rem !important;
            font-weight: 800 !important;
        }}
        .stButton > button:hover,
        .stButton > button:focus,
        [data-testid="stExpander"] .stButton > button:hover,
        [data-testid="stPopover"] > button:hover,
        [data-testid="stFormSubmitButton"] > button:hover {{
            transform: translateY(-2px) scale(1.01) !important;
            box-shadow: 0 10px 24px rgba(56, 189, 248, 0.34) !important;
            background: linear-gradient(180deg, #314566 0%, #223047 100%) !important;
            border-color: #67e8f9 !important;
            color: #ffffff !important;
        }}
        .stButton > button:hover p,
        .stButton > button:hover span,
        .stButton > button:focus p,
        .stButton > button:focus span,
        [data-testid="stExpander"] .stButton > button:hover p,
        [data-testid="stPopover"] > button:hover p,
        [data-testid="stPopover"] > button:hover span,
        [data-testid="stFormSubmitButton"] > button:hover p {{
            color: #ffffff !important;
        }}
        .stButton > button:active,
        [data-testid="stPopover"] > button:active {{
            background-color: #0f172a !important;
            color: #ffffff !important;
        }}
        .stButton > button:disabled {{
            background-color: #334155 !important;
            color: #cbd5e1 !important;
            border-color: #475569 !important;
            opacity: 0.85 !important;
        }}
        .stButton > button:disabled p,
        .stButton > button:disabled span {{
            color: #cbd5e1 !important;
        }}

        /* Primary Vivid Gradient Button (#2563eb -> #4f46e5 -> #0891b2) */
        .stButton > button[kind="primary"],
        [data-testid="stFormSubmitButton"] > button[kind="primary"] {{
            background: linear-gradient(90deg, #2563eb 0%, #4f46e5 55%, #0891b2 100%) !important;
            border: 2px solid #93c5fd !important;
            color: #ffffff !important;
            box-shadow: 0 8px 22px rgba(37, 99, 235, 0.45) !important;
        }}
        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] span,
        [data-testid="stFormSubmitButton"] > button[kind="primary"] p {{
            color: #ffffff !important;
        }}
        .stButton > button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {{
            background: linear-gradient(90deg, #1d4ed8 0%, #4338ca 55%, #0e7490 100%) !important;
            border-color: #ffffff !important;
            color: #ffffff !important;
            box-shadow: 0 12px 28px rgba(6, 182, 212, 0.52) !important;
        }}

        /* =========================================================
           10. BASE44 "AI STUDIO" EXPANDED ORANGE CAT AGENT UI (DARK -> LIGHT)
           ========================================================= */
        .ai-studio-header {{
            background: #131826 !important;
            border: 1px solid #2a3346 !important;
            border-radius: 14px 14px 0 0;
            padding: 0.65rem 0.85rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .ai-studio-title-wrap {{
            display: flex;
            align-items: center;
            gap: 9px;
        }}
        .ai-studio-sparkle {{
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
        }}
        .ai-studio-title {{
            font-size: 0.98rem;
            font-weight: 800;
            color: #f8fafc !important;
            line-height: 1.1;
        }}
        .ai-studio-sub {{
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.66rem;
            font-weight: 700;
            color: #cbd5e1 !important;
            letter-spacing: 0.04em;
            margin-top: 2px;
        }}
        .socratic-guard-pill {{
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 0.18rem 0.58rem;
            border-radius: 999px;
            background: #064e3b !important;
            border: 1px solid #34d399 !important;
            color: #a7f3d0 !important;
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.69rem;
            font-weight: 700;
        }}
        .session-counter-pill {{
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.69rem;
            color: #f1f5f9 !important;
            background: #1e293b !important;
            border: 1px solid #475569 !important;
            padding: 0.18rem 0.55rem;
            border-radius: 8px;
        }}
        .ai-studio-welcome {{
            background: #151b2b !important;
            border: 1px solid #334155 !important;
            border-radius: 14px;
            padding: 0.85rem 0.95rem;
            color: #f1f5f9 !important;
            font-size: 0.88rem;
            line-height: 1.55;
            margin-bottom: 0.55rem;
        }}
        .ai-studio-thinking {{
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
        }}
        .ai-studio-thinking span {{
            color: #f8fafc !important;
        }}
        .ai-studio-spinner {{
            width: 15px;
            height: 15px;
            border: 2px solid #475569;
            border-top-color: #67e8f9;
            border-radius: 50%;
            animation: studioSpin 0.85s linear infinite;
            flex-shrink: 0;
        }}
        @keyframes studioSpin {{
            to {{ transform: rotate(360deg); }}
        }}
        .ai-user-bubble {{
            background: #1e293b !important;
            border: 1px solid #475569 !important;
            border-radius: 12px 12px 4px 12px;
            padding: 0.5rem 0.8rem;
            color: #f8fafc !important;
            font-size: 0.85rem;
            font-weight: 600;
            margin: 0.45rem 0;
            text-align: right;
        }}
        .ai-tutor-card {{
            background: #141a29 !important;
            border: 1px solid #334155 !important;
            border-radius: 14px;
            padding: 0.85rem 0.95rem;
            margin: 0.45rem 0;
            color: #f8fafc !important;
        }}
        .ai-tutor-card-head {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.5rem;
            padding-bottom: 0.35rem;
            border-bottom: 1px solid #263045;
        }}
        .ai-tutor-label {{
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.68rem;
            font-weight: 800;
            color: #a5b4fc !important;
            letter-spacing: 0.04em;
        }}
        .ai-tutor-guard-tag {{
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.66rem;
            color: #6ee7b7 !important;
        }}
        .ai-tutor-body,
        .ai-tutor-body p,
        .ai-tutor-body li {{
            color: #f1f5f9 !important;
            font-size: 0.86rem !important;
            line-height: 1.56 !important;
        }}
        .ai-tutor-body b {{
            color: #ffffff !important;
        }}
        .ai-tutor-body code {{
            background: #1e293b !important;
            color: #67e8f9 !important;
            border: 1px solid #334155 !important;
            padding: 0.08rem 0.32rem !important;
            border-radius: 4px !important;
            font-family: "JetBrains Mono", monospace !important;
            font-size: 0.8rem !important;
        }}
        .ai-studio-input-hint {{
            display: flex;
            justify-content: space-between;
            font-size: 0.71rem;
            color: #cbd5e1 !important;
            margin-top: 0.25rem;
        }}
        .ai-studio-input-hint span {{
            color: #cbd5e1 !important;
        }}

        /* =========================================================
           11. REALISTIC VS CODE EDITOR SHELL + ACE SYNTAX EDITOR
           ========================================================= */
        .vscode-window-shell {{
            background: #1e1e1e !important;
            border: 1px solid #333333 !important;
            border-bottom: none !important;
            border-radius: 12px 12px 0 0;
            overflow: hidden;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
        }}
        .vscode-titlebar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #181818 !important;
            border-bottom: 1px solid #2b2b2b;
            padding: 0.34rem 0.75rem;
            font-size: 0.75rem;
            color: #e5e7eb !important;
        }}
        .vscode-titlebar span {{
            color: #e5e7eb !important;
        }}
        .vscode-traffic {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}
        .vscode-dot {{
            width: 10px;
            height: 10px;
            border-radius: 50%;
            display: inline-block;
        }}
        .vscode-win-controls {{
            display: inline-flex;
            gap: 10px;
            color: #cbd5e1 !important;
            font-family: monospace;
            font-size: 0.76rem;
        }}
        .vscode-menubar {{
            display: flex;
            align-items: center;
            gap: 14px;
            background: #181818 !important;
            border-bottom: 1px solid #2b2b2b;
            padding: 0.22rem 0.85rem;
            font-size: 0.73rem;
            color: #d1d5db !important;
        }}
        .vscode-menubar span {{
            color: #d1d5db !important;
        }}
        .vscode-tabbar-strip {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #181818 !important;
            border: 1px solid #333333 !important;
            border-top: none !important;
            border-bottom: 1px solid #2b2b2b !important;
            padding-right: 0.5rem;
            font-size: 0.76rem;
        }}
        .vscode-tab-active {{
            display: inline-flex;
            align-items: center;
            gap: 7px;
            background: #1e1e1e !important;
            border-top: 2px solid #3794ff;
            border-right: 1px solid #2b2b2b;
            padding: 0.42rem 0.85rem;
            color: #ffffff !important;
            font-weight: 600;
        }}
        .vscode-tab-active span {{
            color: #ffffff !important;
        }}
        .py-badge-icon {{
            display: inline-block;
            padding: 0.05rem 0.3rem;
            border-radius: 3px;
            background: #3776ab !important;
            color: #ffd43b !important;
            font-family: "JetBrains Mono", monospace;
            font-size: 0.65rem;
            font-weight: 800;
        }}
        .vscode-unsaved-dot {{
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #67e8f9;
            display: inline-block;
        }}
        .vscode-breadcrumb {{
            background: #1e1e1e !important;
            border-left: 1px solid #333333;
            border-right: 1px solid #333333;
            border-bottom: 1px solid #2a2a2a;
            padding: 0.2rem 0.85rem;
            font-family: "JetBrains Mono", monospace;
            font-size: 0.72rem;
            color: #cbd5e1 !important;
        }}

        .vscode-activity-bar {{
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
        }}
        .vscode-act-group {{
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 14px;
        }}
        .vscode-act-active {{
            color: #ffffff !important;
            border-left: 2px solid #ffffff;
            padding-left: 6px;
            margin-left: -8px;
        }}

        iframe[title*="streamlit_ace"] {{
            background-color: #1e1e1e !important;
            border: 1px solid #2b2b2b !important;
            border-left: none !important;
            border-radius: 0 !important;
            display: block !important;
        }}

        .vscode-terminal-tabs {{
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
        }}
        .vscode-terminal-tabs span {{
            color: #cbd5e1 !important;
        }}
        .vscode-term-tab-active {{
            color: #ffffff !important;
            border-bottom: 1.5px solid #3794ff;
            padding-bottom: 2px;
        }}
        .vscode-terminal-prompt {{
            font-family: "JetBrains Mono", "Noto Sans TC", Consolas, monospace;
            font-size: 0.79rem;
            background: #181818 !important;
            border: 1px solid #334155 !important;
            border-radius: 6px;
            padding: 0.5rem 0.7rem;
            color: #f1f5f9 !important;
            margin-bottom: 0.45rem;
        }}
        .vscode-terminal-prompt b {{
            color: #ffffff !important;
        }}
        .vscode-terminal-prompt code {{
            background: #1e293b !important;
            color: #7dd3fc !important;
            border: 1px solid #334155 !important;
            padding: 0.08rem 0.3rem !important;
            border-radius: 4px !important;
        }}
        .vscode-terminal-prompt span.ps-prefix {{
            color: #67e8f9 !important;
            font-weight: 600;
        }}
        .vscode-statusbar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            background: #007acc !important;
            color: #ffffff !important;
            padding: 0.22rem 0.75rem;
            border-radius: 0 0 10px 10px;
            font-family: "JetBrains Mono", "Noto Sans TC", sans-serif;
            font-size: 0.72rem;
            font-weight: 600;
            margin-top: 0.25rem;
        }}
        .vscode-statusbar span {{
            color: #ffffff !important;
        }}

        .desktop-dock-strip {{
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
        }}
        .desktop-dock-strip div,
        .desktop-dock-strip span {{
            color: #cbd5e1 !important;
        }}
        .dock-icons {{
            display: inline-flex;
            align-items: center;
            gap: 10px;
        }}
        .dock-pill-vs {{
            background: #1e293b !important;
            border: 1px solid #38bdf8 !important;
            color: #7dd3fc !important;
            padding: 0.05rem 0.4rem;
            border-radius: 5px;
            font-family: "JetBrains Mono", monospace;
            font-weight: 700;
            font-size: 0.68rem;
        }}

        /* Amber & Emerald Console Callout Banners (Light Surface -> Dark Text) */
        [data-testid="stAppViewContainer"] .amber-callout {{
            background: #fffbeb !important;
            border: 1px solid #f59e0b !important;
            border-left: 5px solid #d97706 !important;
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            color: #78350f !important;
            font-size: 0.85rem;
            line-height: 1.48;
            margin-bottom: 0.55rem;
        }}
        [data-testid="stAppViewContainer"] .amber-callout b,
        [data-testid="stAppViewContainer"] .amber-callout span {{
            color: #78350f !important;
        }}
        [data-testid="stAppViewContainer"] .ok-callout {{
            background: #ecfdf5 !important;
            border: 1px solid #10b981 !important;
            border-left: 5px solid #059669 !important;
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            color: #065f46 !important;
            font-size: 0.85rem;
            font-weight: 700;
            margin-bottom: 0.55rem;
        }}
        [data-testid="stAppViewContainer"] .ok-callout b,
        [data-testid="stAppViewContainer"] .ok-callout span {{
            color: #065f46 !important;
        }}

        /* Dedicated Standing Orange Cat AI Agent Panel (Light Peach Surface -> Dark Text) */
        [data-testid="stAppViewContainer"] .cat-card {{
            background: linear-gradient(165deg, #fff7ed 0%, #ffffff 100%) !important;
            border: 1px solid #fdba74 !important;
            border-radius: 16px;
            padding: 0.9rem;
            text-align: center;
            margin-bottom: 0.65rem;
            box-shadow: 0 6px 18px rgba(234, 88, 12, 0.14);
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }}
        [data-testid="stAppViewContainer"] .cat-card div,
        [data-testid="stAppViewContainer"] .cat-card p {{
            color: #0f172a !important;
        }}
        [data-testid="stAppViewContainer"] .cat-card code {{
            background: #ffedd5 !important;
            color: #9a3412 !important;
            border: 1px solid #fdba74 !important;
        }}
        .cat-card:hover {{
            transform: translateY(-2px);
            border-color: #ea580c !important;
        }}
        .cat-photo-frame {{
            display: inline-block;
            padding: 6px;
            border-radius: 16px;
            background: #ffffff;
            border: 1.5px solid #fdba74;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.1);
            animation: catGentleFloat 2.8s ease-in-out infinite alternate;
            margin-bottom: 0.4rem;
        }}
        @keyframes catGentleFloat {{
            0% {{ transform: translateY(0px) scale(1); }}
            100% {{ transform: translateY(-4px) scale(1.02); }}
        }}
        .cat-photo {{
            width: 96px;
            height: auto;
            display: block;
            border-radius: 12px;
        }}
        .cat-fallback {{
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
        }}
        .cat-status-pill {{
            display: inline-block;
            padding: 0.16rem 0.62rem;
            border-radius: 999px;
            background: #ffedd5 !important;
            border: 1px solid #fb923c !important;
            color: #9a3412 !important;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.04em;
        }}

        /* Non-Overlapping Blue Stage Distribution Pills in Instructor View */
        .stage-dist-grid {{
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 6px;
            margin: 0.5rem 0 0.85rem 0;
        }}
        .stage-dist-pill {{
            border-radius: 10px;
            padding: 0.45rem 0.35rem;
            text-align: center;
            border: 1px solid rgba(255, 255, 255, 0.25);
        }}
        .stage-dist-name {{
            font-size: 0.71rem;
            font-weight: 700;
            color: #f8fafc !important;
            line-height: 1.2;
        }}
        .stage-dist-val {{
            font-family: "JetBrains Mono", monospace;
            font-size: 0.96rem;
            font-weight: 800;
            color: #ffffff !important;
            margin-top: 2px;
        }}

        /* Clean Local Self-Check Rubric Grid */
        .rubric-item-card {{
            background: #0d1320 !important;
            border: 1px solid #2b384f !important;
            border-radius: 12px;
            padding: 0.72rem 0.85rem;
            margin-bottom: 0.5rem;
        }}
        .rubric-item-head {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            margin-bottom: 0.25rem;
        }}
        .rubric-item-title {{
            font-size: 0.88rem;
            font-weight: 800;
            color: #93c5fd !important;
        }}
        .rubric-item-badge {{
            font-family: "JetBrains Mono", "Noto Sans TC", monospace;
            font-size: 0.68rem;
            font-weight: 700;
            padding: 0.12rem 0.5rem;
            border-radius: 999px;
            background: #1e293b;
            border: 1px solid #475569;
            color: #e2e8f0 !important;
        }}
        .rubric-item-desc {{
            font-size: 0.84rem;
            color: #cbd5e1 !important;
            line-height: 1.48;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# TOP HEADER, LANGUAGE SELECTOR & 15-SECOND ENTRY OVERVIEW
# =========================================================
def render_language_selector(key_suffix: str) -> None:
    lang_options = ["en", "zh"]
    curr = get_lang()
    chosen = st.radio(
        tr("lang_label"),
        options=lang_options,
        index=lang_options.index(curr),
        format_func=lambda code: "English" if code == "en" else "繁體中文",
        horizontal=True,
        key=f"lang_selector_{key_suffix}",
        label_visibility="collapsed",
    )
    if chosen != curr:
        st.session_state.lang = chosen
        st.rerun()


def render_top_header() -> None:
    st.markdown(
        f"""
        <div class='ethics-top-bar'>
            <span>🛡️ {html_lib.escape(tr('ethics_banner'))}</span>
            <span class='ethics-pill'>{html_lib.escape(tr('ethics_pill'))}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    h_left, h_right = st.columns([3.3, 1.15], gap="medium")
    with h_left:
        title_text = (
            "Logic Bridge Lab"
            if get_lang() == "en"
            else "Logic Bridge Lab · 邏輯橋樑實驗室"
        )
        st.markdown(
            f"""
            <div style='margin-bottom:0.5rem;'>
                <div class='lab-main-title'>{html_lib.escape(title_text)}</div>
                <p class='lab-sub-caption'>{html_lib.escape(tr('project_title'))}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with h_right:
        st.markdown(
            f"<div style='text-align:right; margin-bottom:0.35rem;'><span class='proto-badge'>{html_lib.escape(tr('proto_badge'))}</span></div>",
            unsafe_allow_html=True,
        )
        render_language_selector("header")


def render_overview_landing() -> None:
    """Clean 15-second bilingual onboarding hero + oversized vivid transition CTA."""
    pills_html = "".join(f"<span class='b44-qpill'>{html_lib.escape(p)}</span>" for p in tr("hero_pills"))
    st.markdown(
        f"""
        <div class='b44-fast-hero'>
            <div class='b44-eyebrow'>{html_lib.escape(tr('hero_eyebrow'))}</div>
            <div class='b44-hero-headline'>{html_lib.escape(tr('hero_headline'))}</div>
            <p class='b44-hero-one-liner'>{tr('hero_one_liner')}</p>
            <div class='b44-quick-pills'>{pills_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='hero-cta-zone'>", unsafe_allow_html=True)
    if st.button(tr("start_cta"), type="primary", use_container_width=True):
        st.session_state.show_overview = False
        st.session_state.stage = "Think"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    h_left, h_right = st.columns([1.55, 1.15], gap="large")
    with h_left:
        st.markdown(
            f"""
            <div class='b44-eyebrow'>{html_lib.escape(tr('how_eyebrow'))}</div>
            <div class='b44-section-title'>{html_lib.escape(tr('how_title'))}</div>
            """,
            unsafe_allow_html=True,
        )
    with h_right:
        st.markdown(
            f"<p class='b44-section-sub' style='padding-top:0.45rem;'>{tr('how_sub')}</p>",
            unsafe_allow_html=True,
        )

    m_cols = st.columns(3, gap="medium")
    for idx, move in enumerate(tr("moves")):
        with m_cols[idx]:
            st.markdown(
                f"""
                <div class='b44-move-card'>
                    <div class='b44-move-top'>
                        <div class='b44-move-icon'>{html_lib.escape(move['num'])}</div>
                        <div class='b44-move-step'>{html_lib.escape(move['step'])}</div>
                    </div>
                    <div class='b44-move-heading'>{html_lib.escape(move['head'])}</div>
                    <div class='b44-move-body'>{html_lib.escape(move['body'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    chips_html = "".join(f"<span class='b44-chip'>{html_lib.escape(c)}</span>" for c in tr("concept_chips"))
    st.markdown(
        f"""
        <div class='b44-chip-strip'>
            <div class='b44-chip-header'>
                <span class='b44-eyebrow' style='margin:0;'>{html_lib.escape(tr('chips_eyebrow'))}</span>
                <span style='font-family:"JetBrains Mono","Noto Sans TC",monospace; font-size:0.78rem; color:#cbd5e1;'>{html_lib.escape(tr('chips_badge'))}</span>
            </div>
            <div>{chips_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# TOP 5-STAGE WORKBENCH RAIL & TASK-MAPPED KNOWLEDGE CARD DRAWER
# =========================================================
def render_top_stage_rail(task: Dict[str, Any]) -> None:
    st.markdown("<div class='stage-rail-wrap'>", unsafe_allow_html=True)
    c_ov, c_task, c_stages, c_mode, c_drawer = st.columns([0.74, 1.32, 3.10, 1.06, 0.96], gap="small")

    with c_ov:
        st.markdown(f"<div class='rail-helper-label'>{html_lib.escape(tr('rail_guide'))}</div>", unsafe_allow_html=True)
        if st.button(tr("home_btn"), key="back_to_overview_btn", use_container_width=True):
            st.session_state.show_overview = True
            st.rerun()

    with c_task:
        st.markdown(f"<div class='rail-helper-label'>{html_lib.escape(tr('rail_task'))}</div>", unsafe_allow_html=True)
        proto_tag = "原型" if get_lang() == "zh" else "Prototype"
        chosen_id = st.selectbox(
            "Prototype Task Suite",
            options=TASK_ORDER,
            index=TASK_ORDER.index(st.session_state.selected_task_id),
            format_func=lambda tid: (
                f"{'✓ ' if tid in st.session_state.completed_tasks else ''}"
                f"{get_task_by_id(tid)['short_title']} [{proto_tag}]"
            ),
            label_visibility="collapsed",
        )
        if chosen_id != st.session_state.selected_task_id:
            st.session_state.selected_task_id = chosen_id
            st.rerun()

    with c_stages:
        st.markdown(f"<div class='rail-helper-label'>{html_lib.escape(tr('rail_workflow'))}</div>", unsafe_allow_html=True)
        scols = st.columns([0.96, 0.90, 1.32, 0.92, 0.98], gap="small")
        stage_labels = tr("stage_labels")
        for idx, stg in enumerate(WORKFLOW_STAGES):
            with scols[idx]:
                is_active = st.session_state.stage == stg
                if st.button(
                    stage_labels[stg],
                    key=f"stage_btn_{stg}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                ):
                    st.session_state.stage = stg
                    st.rerun()

    with c_mode:
        st.markdown(f"<div class='rail-helper-label'>{html_lib.escape(tr('rail_mode'))}</div>", unsafe_allow_html=True)
        m1, m2 = st.columns([1.32, 0.88], gap="small")
        with m1:
            mode_val = st.radio(
                "View",
                options=["Student", "Instructor"],
                index=0 if st.session_state.view_mode == "Student" else 1,
                format_func=lambda v: tr("view_student") if v == "Student" else tr("view_instructor"),
                horizontal=True,
                label_visibility="collapsed",
            )
            if mode_val != st.session_state.view_mode:
                st.session_state.view_mode = mode_val
                st.rerun()
        with m2:
            if st.button(tr("reset_btn"), help=tr("reset_help"), use_container_width=True):
                reset_ram_session()
                st.rerun()

    with c_drawer:
        st.markdown(f"<div class='rail-helper-label'>{html_lib.escape(tr('rail_cards'))}</div>", unsafe_allow_html=True)
        with st.popover(tr("kc_btn"), use_container_width=True):
            st.markdown(f"#### {tr('kc_header', short_title=task['short_title'], filename=task['filename'])}")
            st.caption(tr("kc_caption", short_tag=task["short_tag"], filename=task["filename"]))
            for idx, card in enumerate(task["knowledge_cards"]):
                st.markdown(f"**★ {card['title']}** *({tr('kc_active_tag')})*")
                kc1, kc2 = st.columns(2, gap="small")
                with kc1:
                    st.caption(tr("kc_math_label"))
                    st.latex(card["latex"])
                with kc2:
                    st.caption(tr("kc_py_label"))
                    st.code(card["python"], language="python")
                st.button(
                    tr("kc_insert_btn", filename=task["filename"]),
                    key=f"insert_kc_{task['id']}_{card['id']}_{idx}_{get_lang()}",
                    on_click=append_snippet_to_editor,
                    args=(task["id"], card["snippet"]),
                    use_container_width=True,
                )
                st.markdown("---")

            with st.expander(tr("kc_other_expander"), expanded=False):
                for other_id in TASK_ORDER:
                    if other_id == task["id"]:
                        continue
                    other_task = get_task_by_id(other_id)
                    st.markdown(f"**{other_task['short_title']} · {other_task['short_tag']}**")
                    for ocard in other_task["knowledge_cards"]:
                        st.caption(f"• {ocard['title']}")
                        st.code(ocard["python"], language="python")

    st.markdown("</div>", unsafe_allow_html=True)


# =========================================================
# LEFT SCAFFOLD PANE: STUDENT 5-STAGE MORPHING VIEW
# =========================================================
def render_student_think_stage(task: Dict[str, Any]) -> None:
    tid = task["id"]
    st.markdown(f"#### {task['title']}")
    proto_lbl = "原型任務" if get_lang() == "zh" else task["status"]
    st.markdown(
        f"<span class='proto-badge'>{html_lib.escape(proto_lbl)} · {html_lib.escape(task['pedagogy'])} · {html_lib.escape(tr('single_session_tag'))}</span>",
        unsafe_allow_html=True,
    )
    st.write(f"**{tr('your_goal')}** {task['goal']}")

    st.markdown(f"**{tr('concrete_example')}**")
    st.table(task["example_table"])

    st.markdown(
        f"""
        <div class='rule-callout-navy'>
            <p style='margin:0 0 0.4rem 0;'><b>{html_lib.escape(tr('step_rule_label'))}</b> <code>{html_lib.escape(task['simple_rule'])}</code></p>
            <p style='margin:0;'><b>{html_lib.escape(tr('watch_out_label'))}</b> {html_lib.escape(task['watch_out'])}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander(tr("formal_spec_exp"), expanded=False):
        st.latex(task["formal_latex"])
        st.caption(tr("four_stages_cap"))

    with st.expander(tr("srl_exp"), expanded=False):
        st.write(tr("srl_text_1"))
        st.write(tr("srl_text_2"))
        if st.button(tr("timer_btn"), key=f"timer_btn_{tid}", use_container_width=True):
            if st.session_state.think_timer_start is None:
                st.session_state.think_timer_start = time.time()
            st.rerun()
        if st.session_state.think_timer_start is not None:
            elapsed = int(time.time() - st.session_state.think_timer_start)
            rem = max(0, 15 * 60 - elapsed)
            mins, secs = divmod(rem, 60)
            st.caption(tr("timer_active", mins=mins, secs=secs))

    st.markdown(f"**{tr('structured_plan_title', fn_name=task['function_name'])}**")
    placeholders = task["think_placeholders"]
    st.session_state.think_inputs[tid] = st.text_input(
        tr("plan_q1"),
        value=st.session_state.think_inputs[tid],
        placeholder=placeholders["inputs"],
        key=f"ti_{tid}",
    )
    st.session_state.think_step[tid] = st.text_input(
        tr("plan_q2"),
        value=st.session_state.think_step[tid],
        placeholder=placeholders["step"],
        key=f"ts_{tid}",
    )
    st.session_state.think_stop[tid] = st.text_input(
        tr("plan_q3"),
        value=st.session_state.think_stop[tid],
        placeholder=placeholders["stop"],
        key=f"tp_{tid}",
    )

    st.session_state.srl_contract_ack = st.checkbox(
        tr("srl_checkbox"),
        value=st.session_state.srl_contract_ack,
        key=f"srl_chk_{tid}",
    )

    if st.button(
        tr("submit_plan_btn"),
        key=f"submit_plan_{tid}",
        type="primary",
        use_container_width=True,
    ):
        has_plan = any(
            [
                st.session_state.think_inputs[tid].strip(),
                st.session_state.think_step[tid].strip(),
                st.session_state.think_stop[tid].strip(),
            ]
        )
        if not has_plan:
            st.warning(tr("submit_plan_warn"))
        else:
            st.session_state.think_submitted[tid] = True
            st.session_state.stage = "Pair"
            st.rerun()


def render_student_pair_stage(task: Dict[str, Any]) -> None:
    tid = task["id"]
    st.markdown(f"#### {tr('pair_title', short_title=task['short_title'], fn_name=task['function_name'])}")
    if st.session_state.sim_lock_pair:
        st.warning(tr("pair_locked"))
        return

    my_in = html_lib.escape(st.session_state.think_inputs[tid].strip() or tr("pair_not_entered"))
    my_step = html_lib.escape(st.session_state.think_step[tid].strip() or tr("pair_not_entered_short"))
    my_stop = html_lib.escape(st.session_state.think_stop[tid].strip() or tr("pair_not_entered_short"))

    st.markdown(
        f"""
        <div class='scaffold-card'>
            <div style='font-size:0.82rem; font-weight:800; color:#1d4ed8 !important;'>
                {html_lib.escape(tr('pair_your_head', short_title=task['short_title']))}
            </div>
            <p style='margin:0.4rem 0 0.25rem 0; font-size:0.94rem; color:#0f172a !important;'><b>{html_lib.escape(tr('pair_in_lbl'))}</b> {my_in}</p>
            <p style='margin:0.25rem 0; font-size:0.94rem; color:#0f172a !important;'><b>{html_lib.escape(tr('pair_step_lbl'))}</b> {my_step}</p>
            <p style='margin:0.25rem 0 0 0; font-size:0.94rem; color:#0f172a !important;'><b>{html_lib.escape(tr('pair_stop_lbl'))}</b> {my_stop}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    peer = task["simulated_peer"]
    tags_html = "".join(f"<span class='mismatch-tag'>{html_lib.escape(t)}</span>" for t in peer["tags"])
    st.markdown(
        f"""
        <div class='scaffold-card'>
            <div style='font-size:0.8rem; font-weight:800; color:#b45309 !important;'>
                {html_lib.escape(tr('pair_peer_head', short_title=task['short_title']))}
            </div>
            <p style='margin:0.4rem 0 0.25rem 0; font-size:0.94rem; color:#0f172a !important;'><b>{html_lib.escape(tr('pair_in_lbl'))}</b> {html_lib.escape(peer['inputs'])}</p>
            <p style='margin:0.25rem 0; font-size:0.94rem; color:#0f172a !important;'><b>{html_lib.escape(tr('pair_step_lbl'))}</b> {html_lib.escape(peer['state_update'])}</p>
            <p style='margin:0.25rem 0 0.4rem 0; font-size:0.94rem; color:#0f172a !important;'><b>{html_lib.escape(tr('pair_stop_lbl'))}</b> {html_lib.escape(peer['stopping_condition'])}</p>
            <div>{tags_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(tr("pair_zero_note"))
    if st.button(tr("to_genai_btn"), key=f"to_genai_{tid}", type="primary", use_container_width=True):
        st.session_state.stage = "GenAI Support"
        st.rerun()


def render_student_genai_stage(task: Dict[str, Any]) -> None:
    tid = task["id"]
    st.markdown(f"#### {tr('genai_title', short_title=task['short_title'], fn_name=task['function_name'])}")

    if st.session_state.sim_lock_genai:
        st.warning(tr("genai_locked_instr"))
        return

    if not st.session_state.think_submitted.get(tid, False):
        st.warning(tr("genai_locked_srl", short_title=task["short_title"]))
        if st.button(tr("back_think_btn"), key=f"back_think_{tid}", type="primary", use_container_width=True):
            st.session_state.stage = "Think"
            st.rerun()
        return

    cat_uri = _load_asset_image_base64("assets/cat_stand.jpg")
    if cat_uri:
        cat_img = f"<img src='{cat_uri}' alt='Standing Orange Cat AI Agent' class='cat-photo' />"
    else:
        cat_img = "<div class='cat-fallback'>🐱</div>"

    if not st.session_state.cat_agent_open:
        st.markdown(
            f"""
            <div class='cat-card'>
                <div class='cat-photo-frame'>{cat_img}</div><br>
                <span class='cat-status-pill'>{html_lib.escape(tr('cat_standing_pill', short_title=task['short_title']))}</span>
                <div style='font-size:0.96rem; font-weight:800; color:#0f172a !important; margin-top:0.25rem;'>
                    {html_lib.escape(tr('cat_title'))}
                </div>
                <div style='font-size:0.84rem; color:#1e293b !important; margin-top:0.2rem;'>
                    {tr('cat_sub', filename=html_lib.escape(task['filename']))}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button(tr("open_cat_btn"), key=f"open_cat_{tid}", type="primary", use_container_width=True):
            st.session_state.cat_agent_open = True
            st.rerun()

        with st.expander(tr("three_gaps_exp"), expanded=False):
            st.write(tr("three_gaps_body"))
        return

    # Expanded Orange Cat Agent -> Base44 "AI studio" UI scoped to active task
    responses = st.session_state.cat_responses.get(tid, [])
    msg_count = len(responses)

    st.markdown(
        f"""
        <div class='ai-studio-header'>
            <div class='ai-studio-title-wrap'>
                <div class='ai-studio-sparkle'>✦</div>
                <div>
                    <div class='ai-studio-title'>AI studio</div>
                    <div class='ai-studio-sub'>{html_lib.escape(task['short_title'])} · {html_lib.escape(task['filename'])}</div>
                </div>
            </div>
            <span class='socratic-guard-pill'>{html_lib.escape(tr('studio_guard_pill'))}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tc1, tc2, tc3, tc4 = st.columns([1.25, 1.45, 0.45, 0.45], gap="small")
    with tc1:
        if st.button(tr("studio_new_btn"), key=f"studio_new_{tid}", use_container_width=True):
            st.session_state.cat_responses[tid] = []
            st.session_state.cat_show_scope[tid] = False
            st.session_state.cat_copied_notice[tid] = False
            st.rerun()
    with tc2:
        st.markdown(
            f"<div class='session-counter-pill' style='text-align:center; padding:0.55rem 0.4rem;'>{html_lib.escape(tr('studio_session_pill', count=msg_count))}</div>",
            unsafe_allow_html=True,
        )
    with tc3:
        if st.button("🗑", key=f"studio_clear_{tid}", help=tr("studio_clear_help"), use_container_width=True):
            st.session_state.cat_responses[tid] = []
            st.rerun()
    with tc4:
        if st.button("✕", key=f"studio_close_{tid}", help=tr("studio_close_help"), use_container_width=True):
            st.session_state.cat_agent_open = False
            st.rerun()

    mode_options = tr("studio_modes")
    curr_idx = st.session_state.agent_mode_idx % len(mode_options)
    selected_mode = st.selectbox(
        "Cognitive Scaffold Mode",
        options=mode_options,
        index=curr_idx,
        key=f"cat_mode_{tid}_{get_lang()}",
        label_visibility="collapsed",
    )
    new_idx = mode_options.index(selected_mode)
    if new_idx != curr_idx:
        st.session_state.agent_mode_idx = new_idx
        st.rerun()

    if msg_count == 0 and not st.session_state.cat_is_thinking.get(tid, False):
        st.markdown(
            f"""
            <div class='ai-studio-welcome'>
                {tr('studio_welcome', short_title=html_lib.escape(task['short_title']), fn_name=html_lib.escape(task['function_name']))}
            </div>
            """,
            unsafe_allow_html=True,
        )
        suggestions = [
            s.format(fn_name=task["function_name"], short_title=task["short_title"])
            for s in tr("studio_sugs")
        ]
        for idx, sug in enumerate(suggestions):
            if st.button(sug, key=f"studio_sug_{tid}_{idx}_{get_lang()}", use_container_width=True):
                submit_studio_prompt(task, sug)
                st.rerun()

    if st.session_state.cat_is_thinking.get(tid, False):
        pending_q = st.session_state.cat_pending_prompt.get(tid, "")
        st.markdown(
            f"<div class='ai-user-bubble'>{html_lib.escape(pending_q)}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class='ai-studio-thinking'>
                <div class='ai-studio-spinner'></div>
                <span>{html_lib.escape(tr('studio_thinking'))}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        time.sleep(0.32)
        reply = build_socratic_studio_reply(
            prompt_text=pending_q,
            task=task,
            code=st.session_state.code_buffers[tid],
            mode=selected_mode,
            role=st.session_state.active_role,
        )
        st.session_state.cat_responses[tid].append(
            {
                "question": pending_q,
                "html": reply["html"],
                "scope": reply["scope"],
                "plain": reply["plain"],
            }
        )
        st.session_state.cat_is_thinking[tid] = False
        st.session_state.cat_pending_prompt[tid] = ""
        st.rerun()

    for idx, turn in enumerate(responses):
        st.markdown(
            f"<div class='ai-user-bubble'>{html_lib.escape(turn['question'])}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class='ai-tutor-card'>
                <div class='ai-tutor-card-head'>
                    <span class='ai-tutor-label'>{html_lib.escape(tr('studio_tutor_lbl', short_title=task['short_title'].upper()))}</span>
                    <span class='ai-tutor-guard-tag'>{html_lib.escape(tr('studio_guard_tag'))}</span>
                </div>
                <div class='ai-tutor-body'>{turn['html']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if idx == len(responses) - 1:
            if st.button(tr("studio_scope_btn"), key=f"scope_toggle_{tid}_{idx}_{get_lang()}", use_container_width=True):
                st.session_state.cat_show_scope[tid] = not st.session_state.cat_show_scope.get(tid, False)
                st.rerun()
            if st.session_state.cat_show_scope.get(tid, False):
                st.caption(turn["scope"])

            ac1, ac2 = st.columns([0.9, 1.35], gap="small")
            with ac1:
                if st.button(tr("studio_copy_btn"), key=f"copy_reply_{tid}_{idx}_{get_lang()}", use_container_width=True):
                    st.session_state.cat_copied_notice[tid] = True
                    st.rerun()
            with ac2:
                if st.button(tr("studio_log_btn"), key=f"log_audit_{tid}_{idx}_{get_lang()}", type="primary", use_container_width=True):
                    st.session_state.stage = "Audit"
                    st.rerun()

            if st.session_state.cat_copied_notice.get(tid, False):
                st.code(turn["plain"], language="text")

    with st.form(key=f"ai_studio_form_{tid}_{get_lang()}", clear_on_submit=True):
        in_col, send_col = st.columns([4.2, 1.0], gap="small")
        with in_col:
            user_prompt = st.text_input(
                "Ask a question",
                placeholder=tr("studio_input_ph", fn_name=task["function_name"]),
                label_visibility="collapsed",
            )
        with send_col:
            submitted = st.form_submit_button("➤", type="primary", use_container_width=True)
        if submitted and user_prompt.strip():
            submit_studio_prompt(task, user_prompt)
            st.rerun()

    st.markdown(
        f"""
        <div class='ai-studio-input-hint'>
            <span>{html_lib.escape(tr('studio_hint_left'))}</span>
            <span>{html_lib.escape(tr('studio_hint_right'))}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_student_audit_stage(task: Dict[str, Any]) -> None:
    tid = task["id"]
    st.markdown(f"#### {tr('audit_title', short_title=task['short_title'])}")
    st.markdown(
        f"""
        <div class='scaffold-card-amber'>
            <div style='font-size:0.86rem; font-weight:800; color:#78350f !important;'>{html_lib.escape(tr('audit_banner_head'))}</div>
            <div style='font-size:0.88rem; color:#78350f !important; margin-top:0.2rem;'>
                {html_lib.escape(tr('audit_banner_body'))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    hints = task["audit_hints"]
    task_checks = st.session_state.audit_checks_by_task[tid]
    c1 = st.checkbox(hints["check_1"], value=task_checks["check_1"], key=f"aud_1_{tid}_{get_lang()}")
    c2 = st.checkbox(hints["check_2"], value=task_checks["check_2"], key=f"aud_2_{tid}_{get_lang()}")
    c3 = st.checkbox(hints["check_3"], value=task_checks["check_3"], key=f"aud_3_{tid}_{get_lang()}")
    st.session_state.audit_checks_by_task[tid] = {"check_1": c1, "check_2": c2, "check_3": c3}

    st.caption(hints["line_tip"])
    max_lines = max(1, len(st.session_state.code_buffers[tid].splitlines()))
    curr_line = min(st.session_state.audit_verified_line_by_task.get(tid, 1), max_lines)
    line_num = st.number_input(
        tr("audit_line_num", filename=task["filename"]),
        min_value=1,
        max_value=max_lines,
        value=int(curr_line),
        step=1,
        key=f"aud_line_{tid}",
    )
    st.session_state.audit_verified_line_by_task[tid] = int(line_num)

    if st.button(tr("audit_confirm_btn"), key=f"confirm_audit_{tid}", type="primary", use_container_width=True):
        if not (c1 and c2 and c3 and line_num >= 1):
            st.warning(tr("audit_warn"))
        else:
            st.session_state.stage = "Reflect"
            st.rerun()


def render_student_reflect_stage(task: Dict[str, Any]) -> None:
    tid = task["id"]
    st.markdown(f"#### {tr('reflect_title', short_title=task['short_title'])}")
    fb = st.session_state.task_feedback.get(tid)
    status_label = tr("reflect_status_ok") if (fb and fb.get("ok")) else tr("reflect_status_wip")

    st.markdown(
        f"""
        <div class='scaffold-card'>
            <div style='font-size:0.82rem; font-weight:800; color:#1d4ed8 !important;'>{html_lib.escape(tr('reflect_think_head', short_title=task['short_title']))}</div>
            <div style='font-size:0.92rem; color:#0f172a !important; margin-top:0.25rem;'>
                {html_lib.escape(st.session_state.think_step[tid].strip() or tr('reflect_no_note'))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(tr("reflect_code_cap", filename=task["filename"], status=status_label))
    st.code(st.session_state.code_buffers[tid], language="python")

    st.session_state.reflect_habit[tid] = st.text_area(
        f"{task['reflect_prompt']} {tr('reflect_ram_suffix')}",
        value=st.session_state.reflect_habit[tid],
        height=90,
        placeholder=tr("reflect_ph", fn_name=task["function_name"], rule=task["simple_rule"]),
        key=f"ref_txt_{tid}",
    )
    st.caption(tr("reflect_zero_cap"))

    with st.expander(tr("rubric_exp"), expanded=False):
        st.caption(tr("rubric_cap"))
        for item in LOCAL_SELF_CHECK_RUBRIC[get_lang()]:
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

    with st.expander(tr("gov_exp"), expanded=False):
        st.write(tr("gov_p1"))
        st.write(tr("gov_p2"))
        st.write(tr("gov_p3"))


# =========================================================
# LEFT SCAFFOLD PANE: INSTRUCTOR SIMULATED CLASSROOM DEMO
# =========================================================
@st.dialog("Project to Screen · Simulated Bottleneck Comparison", width="large")
def show_bottleneck_dialog(demo: Dict[str, Any], task: Dict[str, Any]) -> None:
    st.markdown(f"### {demo['title']}")
    st.caption(tr("dialog_cap", short_title=task["short_title"], filename=task["filename"]))
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown(f"**{tr('dialog_math')}**")
        st.markdown("<div class='dialog-math-box'>", unsafe_allow_html=True)
        st.latex(demo["math_rule"])
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"**{tr('dialog_buggy')}**")
        st.code(demo["buggy_code"], language="python")
    st.markdown(
        f"""
        <div class='dialog-prompt-box'>
            <p style='margin:0;'><b>{html_lib.escape(tr('dialog_prompt_lbl'))}</b> {html_lib.escape(demo['discussion_prompt'])}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_instructor_view(task: Dict[str, Any]) -> None:
    st.markdown(f"#### {tr('instr_title', short_title=task['short_title'])}")
    st.caption(tr("instr_cap"))

    st.markdown(f"**{tr('instr_dist_head')}**")
    st.markdown(
        """
        <div class='stage-dist-grid'>
            <div class='stage-dist-pill' style='background:#1e3a8a;'>
                <div class='stage-dist-name'>1. Think</div>
                <div class='stage-dist-val'>12</div>
            </div>
            <div class='stage-dist-pill' style='background:#1d4ed8;'>
                <div class='stage-dist-name'>2. Pair</div>
                <div class='stage-dist-val'>9</div>
            </div>
            <div class='stage-dist-pill' style='background:#2563eb;'>
                <div class='stage-dist-name'>3. GenAI</div>
                <div class='stage-dist-val'>6</div>
            </div>
            <div class='stage-dist-pill' style='background:#0284c7;'>
                <div class='stage-dist-name'>4. Audit</div>
                <div class='stage-dist-val'>4</div>
            </div>
            <div class='stage-dist-pill' style='background:#0369a1;'>
                <div class='stage-dist-name'>5. Reflect</div>
                <div class='stage-dist-val'>2</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(f"**{tr('instr_pace_head')}**")
    p1, p2 = st.columns(2, gap="small")
    with p1:
        st.session_state.sim_lock_pair = st.toggle(
            tr("instr_lock_pair"),
            value=st.session_state.sim_lock_pair,
            help=tr("instr_lock_pair_help"),
        )
    with p2:
        st.session_state.sim_lock_genai = st.toggle(
            tr("instr_lock_genai"),
            value=st.session_state.sim_lock_genai,
            help=tr("instr_lock_genai_help"),
        )

    st.markdown(f"**{tr('instr_bn_head', filename=task['filename'])}**")
    active_demo = task["bottleneck_demo"]
    st.markdown(
        f"""
        <div class='scaffold-card-amber'>
            <div style='font-size:0.72rem; font-weight:800; color:#b45309 !important; letter-spacing:0.04em;'>
                {html_lib.escape(active_demo['badge'])}
            </div>
            <div style='font-size:0.9rem; font-weight:800; color:#78350f !important; margin-top:0.2rem;'>
                {html_lib.escape(active_demo['title'])}
            </div>
            <div style='font-size:0.84rem; color:#78350f !important; margin-top:0.25rem;'>
                {html_lib.escape(active_demo['summary'])}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button(tr("instr_proj_btn"), key=f"proj_active_{task['id']}", type="primary", use_container_width=True):
        show_bottleneck_dialog(active_demo, task)

    with st.expander(tr("instr_cross_exp"), expanded=False):
        st.caption(tr("instr_cross_cap"))
        for other_id in TASK_ORDER:
            if other_id == task["id"]:
                continue
            other_task = get_task_by_id(other_id)
            odemo = other_task["bottleneck_demo"]
            st.markdown(
                f"""
                <div class='scaffold-card' style='padding:0.7rem 0.85rem;'>
                    <div style='font-size:0.72rem; font-weight:800; color:#1d4ed8 !important;'>
                        {html_lib.escape(odemo['badge'])}
                    </div>
                    <div style='font-size:0.86rem; font-weight:800; color:#0f172a !important; margin-top:0.15rem;'>
                        {html_lib.escape(odemo['title'])}
                    </div>
                    <div style='font-size:0.82rem; color:#1e293b !important; margin-top:0.18rem;'>
                        {html_lib.escape(odemo['summary'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                f"{tr('instr_proj_btn')} · {other_task['short_title']}",
                key=f"proj_other_{other_id}",
                use_container_width=True,
            ):
                show_bottleneck_dialog(odemo, other_task)

    with st.expander(tr("instr_rubric_exp"), expanded=False):
        for item in LOCAL_SELF_CHECK_RUBRIC[get_lang()]:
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
        st.write(tr("instr_teacher_note"))


# =========================================================
# RIGHT IDE PANE: REALISTIC VS CODE EDITOR + RAM CONSOLE + DESKTOP DOCK
# =========================================================
def render_vscode_ide_pane(task: Dict[str, Any]) -> None:
    tid = task["id"]
    rev = st.session_state.ace_rev.get(tid, 0)
    current_code = st.session_state.code_buffers.get(tid, task["starter_code"])
    is_dirty = current_code.strip() != task["starter_code"].strip()
    dirty_dot = "<span class='vscode-unsaved-dot' title='Modified in RAM'></span>" if is_dirty else ""

    st.markdown(
        f"""
        <div class='vscode-window-shell'>
            <div class='vscode-titlebar'>
                <div class='vscode-traffic'>
                    <span class='vscode-dot' style='background:#ff5f56;'></span>
                    <span class='vscode-dot' style='background:#ffbd2e;'></span>
                    <span class='vscode-dot' style='background:#27c93f;'></span>
                    <span style='margin-left:8px; font-weight:600; color:#e5e7eb;'>
                        Visual Studio Code — {html_lib.escape(task['filename'])} ({html_lib.escape(task['short_title'])})
                    </span>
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

    tab_col, run_col, rst_col = st.columns([2.95, 1.48, 0.55], gap="small")
    with tab_col:
        st.markdown(
            f"""
            <div class='vscode-tabbar-strip'>
                <div class='vscode-tab-active'>
                    <span class='py-badge-icon'>PY</span>
                    <span>{html_lib.escape(task['filename'])}</span>
                    {dirty_dot}
                </div>
                <span style='color:#cbd5e1; font-size:0.71rem; padding-right:0.4rem;'>{html_lib.escape(task['short_title'])}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with run_col:
        run_clicked = st.button(
            tr("vscode_run_label"),
            key=f"vscode_run_{tid}",
            type="primary",
            help=tr("vscode_run_help", filename=task["filename"]),
            use_container_width=True,
        )
    with rst_col:
        reset_clicked = st.button(
            "↺",
            key=f"vscode_reset_{tid}",
            help=tr("vscode_reset_help", filename=task["filename"]),
            use_container_width=True,
        )

    st.markdown(
        f"""
        <div class='vscode-breadcrumb'>
            logic-bridge-workspace &rsaquo; {html_lib.escape(tid)} &rsaquo; {html_lib.escape(task['filename'])} &rsaquo; def {html_lib.escape(task['function_name'])}()
        </div>
        """,
        unsafe_allow_html=True,
    )

    act_col, ed_col = st.columns([0.11, 1.89], gap="small")
    with act_col:
        st.markdown(
            """
            <div class='vscode-activity-bar'>
                <div class='vscode-act-group'>
                    <svg class='vscode-act-active' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                        <path d='M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z'></path>
                        <polyline points='14 2 14 8 20 8'></polyline>
                    </svg>
                    <svg width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                        <circle cx='11' cy='11' r='8'></circle>
                        <line x1='21' y1='21' x2='16.65' y2='16.65'></line>
                    </svg>
                    <svg width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                        <circle cx='18' cy='18' r='3'></circle>
                        <circle cx='6' cy='6' r='3'></circle>
                        <path d='M13 6h3a2 2 0 0 1 2 2v7'></path>
                        <line x1='6' y1='9' x2='6' y2='21'></line>
                    </svg>
                    <svg width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                        <polygon points='5 3 19 12 5 21 5 3'></polygon>
                    </svg>
                </div>
                <div class='vscode-act-group'>
                    <svg width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                        <rect x='3' y='3' width='7' height='7'></rect>
                        <rect x='14' y='3' width='7' height='7'></rect>
                        <rect x='14' y='14' width='7' height='7'></rect>
                        <rect x='3' y='14' width='7' height='7'></rect>
                    </svg>
                    <svg width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'>
                        <circle cx='12' cy='12' r='3'></circle>
                        <path d='M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z'></path>
                    </svg>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with ed_col:
        edited_code = st_ace(
            value=current_code,
            language="python",
            theme="tomorrow_night_eighties",
            key=f"ace_editor_{tid}_{rev}",
            height=318,
            font_size=14,
            tab_size=4,
            show_gutter=True,
            show_print_margin=False,
            wrap=False,
            auto_update=True,
        )

    if edited_code is not None and edited_code != current_code:
        st.session_state.code_buffers[tid] = edited_code
        current_code = edited_code

    if reset_clicked:
        st.session_state.code_buffers[tid] = task["starter_code"]
        st.session_state.ace_rev[tid] = rev + 1
        st.session_state.task_feedback.pop(tid, None)
        st.rerun()

    if run_clicked:
        res = evaluate_task_in_ram(current_code, task)
        st.session_state.task_feedback[tid] = res
        if res["ok"] and tid not in st.session_state.completed_tasks:
            st.session_state.completed_tasks.append(tid)

    st.markdown(
        """
        <div class='vscode-terminal-tabs'>
            <div style='display:flex; gap:16px;'>
                <span>PROBLEMS</span>
                <span>OUTPUT</span>
                <span>DEBUG CONSOLE</span>
                <span class='vscode-term-tab-active'>TERMINAL</span>
            </div>
            <span>pwsh · Python 3.11 (RAM)</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    fb = st.session_state.task_feedback.get(tid)
    if not fb:
        pub_t = task["public_tests"][0]
        pub_sig = f"{task['function_name']}{pub_t['input']} == {pub_t['expected']}"
        st.markdown(
            f"""
            <div class='vscode-terminal-prompt'>
                <span class='ps-prefix'>PS C:\\logic-bridge&gt;</span> python {html_lib.escape(task['filename'])}<br>
                {tr('term_ready', short_title=html_lib.escape(task['short_title']), pub_sig=html_lib.escape(pub_sig))}
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        if fb["ok"]:
            st.markdown(
                f"<div class='ok-callout'>✓ {html_lib.escape(fb['message'])}</div>",
                unsafe_allow_html=True,
            )
        else:
            if fb.get("callout"):
                l1, l2 = fb["callout"]
                st.markdown(
                    f"""
                    <div class='amber-callout'>
                        <b>{html_lib.escape(l1)}</b><br>
                        <span>{html_lib.escape(l2)}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            if fb.get("traceback"):
                st.code(fb["traceback"], language="text")

        if fb.get("details"):
            table_rows = [
                {
                    tr("col_scope"): d["Scope"],
                    tr("col_input"): d["Input"],
                    tr("col_expected"): d["Expected"],
                    tr("col_actual"): d["Actual"],
                    tr("col_result"): d["Result"],
                }
                for d in fb["details"]
            ]
            st.table(table_rows)

        if fb.get("trace"):
            st.markdown(f"**{tr('term_trace_lbl')}**")
            st.code("\n".join(fb["trace"]), language="text")

    line_cnt = max(1, len(current_code.splitlines()))
    last_line_len = len(current_code.splitlines()[-1]) + 1 if current_code.splitlines() else 1
    st.markdown(
        f"""
        <div class='vscode-statusbar'>
            <span>⎇ main* &nbsp;|&nbsp; ✓ RAM-Only Sandbox &nbsp;|&nbsp; {html_lib.escape(task['short_title'])}</span>
            <span>Ln {line_cnt}, Col {last_line_len} &nbsp;|&nbsp; Spaces: 4 &nbsp;|&nbsp; UTF-8 &nbsp;|&nbsp; Python 3.11</span>
        </div>
        <div class='desktop-dock-strip'>
            <div class='dock-icons'>
                <span>⊞</span>
                <span>🔍</span>
                <span class='dock-pill-vs'>VS Code · {html_lib.escape(task['filename'])}</span>
                <span>🐱 AI Studio</span>
            </div>
            <div>{html_lib.escape(tr('dock_note', short_title=task['short_title']))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# MAIN APPLICATION SHELL
# =========================================================
def main() -> None:
    init_session_state()
    inject_global_styles()
    render_splash_or_transition_hook()

    render_top_header()

    if st.session_state.show_overview:
        render_overview_landing()
        return

    task = get_task_by_id(st.session_state.selected_task_id)
    render_top_stage_rail(task)

    left_pane, right_pane = st.columns([0.96, 1.04], gap="medium")

    with left_pane:
        with st.container(border=True):
            if st.session_state.view_mode == "Instructor":
                render_instructor_view(task)
            else:
                stage = st.session_state.stage
                if stage == "Think":
                    render_student_think_stage(task)
                elif stage == "Pair":
                    render_student_pair_stage(task)
                elif stage == "GenAI Support":
                    render_student_genai_stage(task)
                elif stage == "Audit":
                    render_student_audit_stage(task)
                else:
                    render_student_reflect_stage(task)

    with right_pane:
        with st.container(border=True):
            render_vscode_ide_pane(task)


if __name__ == "__main__":
    main()
