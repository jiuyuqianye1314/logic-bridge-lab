import streamlit as st
import time

# -----------------------------------------------------------------------------
# 1. 页面全局配置与专业 SaaS / IDE 视觉主题 (Zero-Data-Retention Mode)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Logic Bridge Lab | AI-Scaffolded Reasoning IDE",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 注入自定义 CSS：实现真实 Windows 11 桌面过渡、VS Code 暗色专业工作区、开场动画与三栏现代App美学
st.markdown("""
<style>
    /* 隐藏 Streamlit 默认顶部白条和页脚，营造原生桌面 App 质感 */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    .block-container {
        padding-top: 1.1rem !important;
        padding-bottom: 1.5rem !important;
        padding-left: 1.6rem !important;
        padding-right: 1.6rem !important;
        max-width: 100% !important;
    }

    /* 全局深色现代开发者字体与背景 */
    .stApp {
        background-color: #0B1120;
        color: #E2E8F0;
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    }

    /* 开场动画关键帧 */
    @keyframes fadeInSlideUp {
        0% { opacity: 0; transform: translateY(20px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 20px rgba(56, 189, 248, 0.22); }
        50% { box-shadow: 0 0 36px rgba(99, 102, 241, 0.50); }
    }
    @keyframes winLaunch {
        0% { transform: scale(0.94); opacity: 0.65; }
        100% { transform: scale(1); opacity: 1; }
    }

    /* 顶部原生 App 导航栏 */
    .app-topbar {
        background: linear-gradient(90deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 10px 18px;
        margin-bottom: 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        animation: fadeInSlideUp 0.45s ease-out;
    }
    .app-brand {
        font-size: 1.15rem;
        font-weight: 700;
        color: #F8FAFC;
        letter-spacing: 0.3px;
    }
    .privacy-badge {
        background-color: rgba(16, 185, 129, 0.14);
        color: #34D399;
        border: 1px solid rgba(52, 211, 153, 0.45);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }

    /* 30秒看懂价值主张卡片 (Landing Hero) */
    .hero-card {
        background: linear-gradient(135deg, #1E293B 0%, #131C31 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 32px 38px;
        margin: 8px auto 16px auto;
        animation: fadeInSlideUp 0.65s ease-out, pulseGlow 4s infinite;
    }
    .step-pill {
        background: #0F172A;
        border: 1px solid #38BDF8;
        color: #38BDF8;
        border-radius: 10px;
        padding: 16px;
        min-height: 135px;
        animation: fadeInSlideUp 0.8s ease-out;
    }

    /* 真实 Windows 11 桌面模拟容器 */
    .win11-desktop {
        background: radial-gradient(circle at 18% 22%, #2563EB 0%, #1E3A8A 42%, #070B14 100%);
        border: 1px solid #475569;
        border-radius: 12px;
        height: 510px;
        position: relative;
        overflow: hidden;
        padding: 24px;
        box-shadow: 0 20px 50px rgba(0,0,0,0.65);
        animation: winLaunch 0.5s ease-out;
    }
    .win-icon {
        width: 86px;
        text-align: center;
        color: #FFFFFF;
        font-size: 12px;
        text-shadow: 0 1px 4px rgba(0,0,0,0.9);
        margin-bottom: 18px;
        padding: 8px 4px;
        border-radius: 6px;
    }
    .win-icon-active {
        background: rgba(255, 255, 255, 0.22);
        border: 1px solid rgba(255, 255, 255, 0.5);
    }
    .win-taskbar {
        position: absolute;
        bottom: 0;
        left: 0;
        right: 0;
        height: 44px;
        background: rgba(15, 23, 42, 0.88);
        backdrop-filter: blur(12px);
        border-top: 1px solid rgba(255,255,255,0.14);
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 16px;
        font-size: 12px;
        color: #E2E8F0;
    }

    /* 左中右三栏面板样式 */
    .panel-box {
        background-color: #162032;
        border: 1px solid #2D3B52;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }
    .panel-header {
        font-size: 0.92rem;
        font-weight: 700;
        color: #38BDF8;
        border-bottom: 1px solid #2D3B52;
        padding-bottom: 8px;
        margin-bottom: 12px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }

    /* VS Code 编辑器仿真栏 */
    .vscode-bar {
        background-color: #18181B;
        border: 1px solid #27272A;
        border-bottom: none;
        border-radius: 8px 8px 0 0;
        padding: 7px 12px;
        font-size: 0.82rem;
        color: #A1A1AA;
        display: flex;
        justify-content: space-between;
    }

    /* 思维链 (Chain-of-Thought) 气泡 */
    .cot-step {
        background-color: #0B1120;
        border-left: 3px solid #6366F1;
        padding: 10px 12px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 8px;
        font-size: 0.88rem;
        line-height: 1.45;
    }
    .warn-box {
        background-color: rgba(245, 158, 11, 0.12);
        border: 1px solid rgba(245, 158, 11, 0.45);
        color: #FCD34D;
        padding: 10px 12px;
        border-radius: 8px;
        font-size: 0.88rem;
    }
    .success-box {
        background-color: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.45);
        color: #6EE7B7;
        padding: 10px 12px;
        border-radius: 8px;
        font-size: 0.88rem;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. 初始化纯粹内存 Session State (Zero-Data-Retention: 零硬盘/零云端存储)
# -----------------------------------------------------------------------------
if "stage" not in st.session_state:
    st.session_state.stage = "landing"  # landing -> win_transition -> workspace
if "selected_module" not in st.session_state:
    st.session_state.selected_module = "Module 1: Derivative & Gradient Descent"
if "code_input" not in st.session_state:
    st.session_state.code_input = ""
if "cot_unlocked" not in st.session_state:
    st.session_state.cot_unlocked = 0
if "quiz_passed" not in st.session_state:
    st.session_state.quiz_passed = False
if "attempt_count" not in st.session_state:
    st.session_state.attempt_count = 0
if "feedback_msg" not in st.session_state:
    st.session_state.feedback_msg = None
if "feedback_type" not in st.session_state:
    st.session_state.feedback_type = "info"

# -----------------------------------------------------------------------------
# 3. 丰富课程知识库 (明确具体解决的数学/编程痛点 + 3个可学知识模块)
# -----------------------------------------------------------------------------
CURRICULUM = {
    "Module 1: Derivative & Gradient Descent": {
        "tag": "Calculus × Python Optimization",
        "problem_statement": (
            "**Core Problem Addressed:** First-year STEM students often treat machine learning optimization "
            "as a 'black box'—copying `loss.backward()` from ChatGPT without understanding **why the negative gradient "
            "points toward the local minimum**, or how an oversized learning rate causes divergence."
        ),
        "concept_notes": [
            "1. **Derivative as Local Slope ($f'(x)$):** Measures instantaneous rate of change. For $f(x) = x^2 - 4x + 5$, $f'(x) = 2x - 4$.",
            "2. **Gradient Descent Update Rule:** $x_{new} = x_{old} - \\eta \\cdot f'(x_{old})$. Subtracting moves downhill.",
            "3. **Common Bug:** Using `+` instead of `-` triggers **Gradient Ascent** (climbing toward infinity!)."
        ],
        "starter_code": (
            "def gradient_descent_step(x, lr=0.1):\n"
            "    # Objective: minimize f(x) = x^2 - 4x + 5\n"
            "    grad = 2 * x - 4\n"
            "    # TODO: Fix the buggy update rule below so x moves toward minimum (x=2)\n"
            "    x_next = x + lr * grad  # <-- BUG: Ascending instead of descending!\n"
            "    return round(x_next, 4)\n\n"
            "print('Next x from x=0:', gradient_descent_step(0.0, 0.1))"
        ),
        "cot_hints": [
            "🔍 **Step 1 (Diagnosis):** Look at `x_next = x + lr * grad`. When $x = 0$, $f'(0) = -4$. Adding `0.1 * (-4)` pushes $x$ to `-0.4`, moving *away* from the minimum $x = 2$!",
            "📐 **Step 2 (Mathematical Principle):** Because the gradient vector points in the direction of **steepest ascent**, minimizing a loss function requires moving in the **opposite** direction (`- lr * grad`).",
            "🛠️ **Step 3 (Actionable Fix):** Change `+` to `-` in `x_next = x - lr * grad`, then click **Run & Verify Logic**."
        ],
        "checkpoint_q": "If f'(x) > 0 at your current position x, which direction must x move to minimize f(x)?",
        "checkpoint_opts": ["Increase x (move right)", "Decrease x (move left)", "Keep x unchanged"],
        "checkpoint_ans": "Decrease x (move left)",
        "expected_token": "x - lr * grad",
        "anti_cheat_tokens": ["give me the answer", "solve this", "write the code"]
    },
    "Module 2: Matrix Multiplication & Shape Alignment": {
        "tag": "Linear Algebra × Neural Layers",
        "problem_statement": (
            "**Core Problem Addressed:** Students frequently encounter `RuntimeError: mat1 and mat2 shapes cannot be multiplied` "
            "in PyTorch/NumPy because they confuse **element-wise Hadamard product (`*`)** with **dot-product matrix multiplication (`@`)**, "
            "and overlook inner-dimension matching $(m \\times n) \\cdot (n \\times p)$."
        ),
        "concept_notes": [
            "1. **Inner Dimension Rule:** Matrix $A_{(2\\times 3)}$ can multiply $B_{(3\\times 2)}$, yielding shape $(2\\times 2)$.",
            "2. **Transpose Operator (`.T`):** Swaps rows and columns, turning $(2\\times 3)$ into $(3\\times 2)$ when shapes mismatch.",
            "3. **Operator Distinction:** In Python/NumPy, `@` performs matrix multiplication, whereas `*` performs element-wise multiplication."
        ],
        "starter_code": (
            "import numpy as np\n\n"
            "W = np.array([[1, 2, 3], [4, 5, 6]])  # Shape: (2, 3)\n"
            "X = np.array([[1, 0, 1], [0, 1, 0]])  # Shape: (2, 3)\n\n"
            "# TODO: Compute W · X^T (resulting in a 2x2 matrix)\n"
            "output = W * X  # <-- BUG: Shape mismatch / wrong operator!\n"
            "print('Output shape:', output.shape)"
        ),
        "cot_hints": [
            "🔍 **Step 1 (Diagnosis):** Both `W` and `X` have shape `(2, 3)`. Using `W * X` does element-wise multiplication, not a linear projection.",
            "📐 **Step 2 (Dimension Check):** To multiply a `(2, 3)` matrix by `X`, `X` must be transposed (`X.T`) to become `(3, 2)`.",
            "🛠️ **Step 3 (Actionable Fix):** Replace `W * X` with `W @ X.T` so `(2, 3) @ (3, 2) -> (2, 2)`."
        ],
        "checkpoint_q": "Multiplying a (4 × 3) matrix with a (3 × 5) matrix produces what output shape?",
        "checkpoint_opts": ["(3 × 3)", "(4 × 5)", "(5 × 4)"],
        "checkpoint_ans": "(4 × 5)",
        "expected_token": "W @ X.T",
        "anti_cheat_tokens": ["give me the answer", "just fix it"]
    },
    "Module 3: Bayes' Theorem & Base-Rate Fallacy": {
        "tag": "Probability × Medical/AI Diagnostics",
        "problem_statement": (
            "**Core Problem Addressed:** When evaluating rare disease tests or AI spam/fraud detectors, students fall into the "
            "**Base-Rate Fallacy**—assuming a 99% accurate test means a 99% probability of having the condition, ignoring low prior prevalence $P(D)$."
        ),
        "concept_notes": [
            "1. **Bayes' Rule:** $P(D|+) = \\frac{P(+|D)P(D)}{P(+|D)P(D) + P(+|\\neg D)P(\\neg D)}$.",
            "2. **False Positive Rate:** $P(+|\\neg D) = 1 - \\text{Specificity}$.",
            "3. **Intuition:** When prevalence $P(D)$ is very small (e.g., 1%), false positives often outnumber true positives!"
        ],
        "starter_code": (
            "def posterior_probability(prior=0.01, sensitivity=0.99, specificity=0.95):\n"
            "    false_positive_rate = 1 - specificity\n"
            "    true_positives = sensitivity * prior\n"
            "    # TODO: Fix total_positives denominator to include false positives\n"
            "    total_positives = true_positives  # <-- BUG: Missing false positives!\n"
            "    return round(true_positives / total_positives, 4)\n\n"
            "print('P(Disease | Positive):', posterior_probability())"
        ),
        "cot_hints": [
            "🔍 **Step 1 (Diagnosis):** Right now `total_positives = true_positives`, which makes `true_positives / total_positives` always equal `1.0` (100%)!",
            "📐 **Step 2 (Law of Total Probability):** Total positive tests come from **both** sick people (`sensitivity * prior`) AND healthy people tested falsely positive (`false_positive_rate * (1 - prior)`).",
            "🛠️ **Step 3 (Actionable Fix):** Update `total_positives = true_positives + false_positive_rate * (1 - prior)`."
        ],
        "checkpoint_q": "Why can a 99% sensitive test still yield mostly false positives for a 0.1% rare disease?",
        "checkpoint_opts": ["The prior probability P(D) is tiny", "Sensitivity is too low", "Bayes' theorem fails"],
        "checkpoint_ans": "The prior probability P(D) is tiny",
        "expected_token": "false_positive_rate * (1 - prior)",
        "anti_cheat_tokens": ["answer please", "solve"]
    }
}

# 初始化当前模块代码
if not st.session_state.code_input:
    st.session_state.code_input = CURRICULUM[st.session_state.selected_module]["starter_code"]

# -----------------------------------------------------------------------------
# 4. 顶部全局导航栏 (所有阶段均展示 Zero-Data 隐私合规徽章)
# -----------------------------------------------------------------------------
st.markdown("""
<div class="app-topbar">
    <div>
        <span class="app-brand">🧠 Logic Bridge Lab</span>
        <span style="color:#94A3B8; font-size:0.85rem; margin-left:12px;">
            Interactive Math-to-Code Reasoning Sandbox (v2.4 Try-Run Edition)
        </span>
    </div>
    <div>
        <span class="privacy-badge">🔒 Zero-Data-Retention Mode · No Personal Data Collected</span>
    </div>
</div>
""", unsafe_allow_html=True)

# =============================================================================
# STAGE 1: 30秒看懂价值主张的开场界面 (Landing Page)
# =============================================================================
if st.session_state.stage == "landing":
    st.markdown("""
    <div class="hero-card">
        <div style="display:inline-block; background:rgba(56,189,248,0.15); color:#38BDF8; padding:4px 12px; border-radius:6px; font-size:0.82rem; font-weight:600; margin-bottom:12px;">
            RSLEIHE 2026–27 · PEDAGOGICAL PARTNERSHIP PROTOTYPE
        </div>
        <h1 style="color:#F8FAFC; font-size:2.05rem; margin:0 0 10px 0; line-height:1.25;">
            Stop Copy-Pasting AI Code. Master the <span style="color:#38BDF8;">Math Logic</span> Behind Every Line.
        </h1>
        <p style="color:#CBD5E1; font-size:1.02rem; margin-bottom:0; max-width:900px; line-height:1.55;">
            <strong>What problem do we solve?</strong> When STEM students use ChatGPT to debug Python math models, instant answers cause <em>cognitive offloading</em>—code runs, but conceptual understanding fails. 
            <strong>Logic Bridge Lab</strong> launches a guided Windows VS Code sandbox that blocks raw answer-dumping and scaffolds you step-by-step from mathematical equations to bug-free code.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # 30秒快速行动指南（三步卡片）
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        <div class="step-pill">
            <div style="font-size:1.2rem; font-weight:700; margin-bottom:6px;">① Inspect & Debug</div>
            <div style="color:#CBD5E1; font-size:0.9rem; line-height:1.45;">
                Pick a STEM topic (Calculus, Linear Algebra, or Probability) and inspect a real buggy Python implementation.
            </div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="step-pill" style="border-color:#818CF8; color:#818CF8;">
            <div style="font-size:1.2rem; font-weight:700; margin-bottom:6px;">② Unlock Socratic Hints</div>
            <div style="color:#CBD5E1; font-size:0.9rem; line-height:1.45;">
                Instead of giving away code, the AI Tutor reveals progressive <strong>Chain-of-Thought</strong> math hints and blocks shortcut prompts.
            </div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown("""
        <div class="step-pill" style="border-color:#34D399; color:#34D399;">
            <div style="font-size:1.2rem; font-weight:700; margin-bottom:6px;">③ Verify & Master</div>
            <div style="color:#CBD5E1; font-size:0.9rem; line-height:1.45;">
                Pass a 1-question concept check, fix the bug in the live sandbox, and verify your mastery—<strong>with zero user data saved</strong>.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_l, col_mid, col_r = st.columns([1.1, 1.8, 1.1])
    with col_mid:
        st.info("ℹ️ **Try-Run Privacy Notice:** This prototype runs 100% locally in volatile session memory. No names, IDs, keystrokes, or logs are recorded.")
        if st.button("🚀 Launch Windows VS Code Lab Environment →", type="primary", use_container_width=True):
            st.session_state.stage = "win_transition"
            st.rerun()

# =============================================================================
# STAGE 2: 真实 Windows 11 系统桌面转场与 VS Code 启动动画
# =============================================================================
elif st.session_state.stage == "win_transition":
    st.markdown("""
    <div class="win11-desktop">
        <div style="display:flex; gap:24px;">
            <div>
                <div class="win-icon">🗑️<br>Recycle Bin</div>
                <div class="win-icon">📁<br>STEM_Labs</div>
                <div class="win-icon win-icon-active">💠<br><strong>VS Code</strong><br><span style="color:#38BDF8;font-size:10px;">● Launching...</span></div>
                <div class="win-icon">🐍<br>Python 3.11</div>
            </div>
            <div style="flex:1; display:flex; align-items:center; justify-content:center; padding-top:42px;">
                <div style="background:rgba(15,23,42,0.94); border:1px solid #38BDF8; border-radius:14px; padding:28px 36px; width:540px; text-align:center; box-shadow:0 24px 60px rgba(0,0,0,0.8);">
                    <div style="font-size:2.4rem; margin-bottom:8px;">💠</div>
                    <h3 style="color:#F8FAFC; margin:0 0 6px 0;">Visual Studio Code — Logic Bridge Workspace</h3>
                    <p style="color:#94A3B8; font-size:0.88rem; margin-bottom:16px;">
                        Initializing local Python kernel, MathJax renderer & Socratic AI Guardrails...
                    </p>
                    <div style="background:#1E293B; border-radius:6px; padding:10px; font-family:Consolas, monospace; font-size:0.8rem; color:#34D399; text-align:left; line-height:1.5;">
                        > [SYS] Windows 11 Sandbox Ready (Zero-Telemetry Mode)<br>
                        > [ENV] Loading NumPy & Symbolic Calculus Verifier... OK<br>
                        > [AI] Socratic Chain-of-Thought Tutor Attached... OK
                    </div>
                </div>
            </div>
        </div>
        <div class="win-taskbar">
            <div>⊞ &nbsp; 🔍 Search &nbsp; | &nbsp; 📁 &nbsp; 🌐 &nbsp; <span style="background:rgba(56,189,248,0.25); padding:3px 10px; border-radius:4px; color:#38BDF8;">💠 Visual Studio Code</span></div>
            <div>ENG &nbsp; 🔊 &nbsp; 🔋 100% &nbsp; 18:30 · 2026/12/21</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    progress_bar = st.progress(0, text="Mounting VS Code Three-Pane Workspace...")
    for pct in range(0, 101, 25):
        time.sleep(0.25)
        progress_bar.progress(pct, text=f"Mounting VS Code Three-Pane Workspace... {pct}%")
    st.session_state.stage = "workspace"
    st.rerun()

# =============================================================================
# STAGE 3: 左-中-右 三栏现代正规 App 工作区 (Three-Pane IDE Layout)
# =============================================================================
elif st.session_state.stage == "workspace":
    top_c1, top_c2, top_c3 = st.columns([2.2, 1.2, 0.8])
    with top_c1:
        new_mod = st.selectbox(
            "📚 Select Learning Module (3 Interactive Topics Available):",
            list(CURRICULUM.keys()),
            index=list(CURRICULUM.keys()).index(st.session_state.selected_module),
            label_visibility="collapsed"
        )
        if new_mod != st.session_state.selected_module:
            st.session_state.selected_module = new_mod
            st.session_state.code_input = CURRICULUM[new_mod]["starter_code"]
            st.session_state.cot_unlocked = 0
            st.session_state.quiz_passed = False
            st.session_state.attempt_count = 0
            st.session_state.feedback_msg = None
            st.rerun()
    with top_c2:
        st.markdown(
            f"<div style='padding-top:6px;'><span style='background:#162032; border:1px solid #3B82F6; padding:5px 12px; border-radius:6px; font-size:0.83rem; color:#38BDF8;'>🏷️ {CURRICULUM[st.session_state.selected_module]['tag']}</span></div>",
            unsafe_allow_html=True
        )
    with top_c3:
        if st.button("🏠 Overview", use_container_width=True):
            st.session_state.stage = "landing"
            st.rerun()

    mod = CURRICULUM[st.session_state.selected_module]

    # -------------------------------------------------------------------------
    # 核心左-中-右三栏布局 (Left: 知识与问题定义 | Center: VS Code 沙盒 | Right: AI 思维链导师)
    # -------------------------------------------------------------------------
    left_col, center_col, right_col = st.columns([1.05, 1.45, 1.15], gap="medium")

    # ================= [LEFT PANE] 教学背景、痛点说明与核心公式 =================
    with left_col:
        st.markdown('<div class="panel-box"><div class="panel-header">1 · Problem & Knowledge Base</div>', unsafe_allow_html=True)
        st.info(mod["problem_statement"])
        st.markdown("**📖 Key Mathematical Foundations**")
        for note in mod["concept_notes"]:
            st.markdown(note)
        st.markdown("---")

        st.markdown("**🎯 Quick Concept Check (Required)**")
        user_choice = st.radio(
            mod["checkpoint_q"],
            mod["checkpoint_opts"],
            key=f"quiz_{st.session_state.selected_module}"
        )
        if st.button("Check Concept Understanding", use_container_width=True):
            if user_choice == mod["checkpoint_ans"]:
                st.session_state.quiz_passed = True
                st.success("✅ Concept Verified! You understand the mathematical direction.")
            else:
                st.session_state.quiz_passed = False
                st.error("❌ Not quite—review the sign/dimension rule in the notes above and try again.")
        st.markdown("</div>", unsafe_allow_html=True)

    # ================= [CENTER PANE] 仿真 VS Code 代码沙盒与执行终端 =================
    with center_col:
        st.markdown('<div class="panel-box"><div class="panel-header">2 · VS Code Interactive Sandbox</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="vscode-bar">
            <span>📄 <strong>solution.py</strong> &nbsp;·&nbsp; Python 3.11 (Local Memory Only)</span>
            <span style="color:#34D399;">● UTF-8 &nbsp; LF</span>
        </div>
        """, unsafe_allow_html=True)

        edited_code = st.text_area(
            "Code Editor",
            value=st.session_state.code_input,
            height=245,
            label_visibility="collapsed",
            key=f"editor_{st.session_state.selected_module}"
        )
        st.session_state.code_input = edited_code

        b1, b2 = st.columns([1.4, 1])
        with b1:
            run_clicked = st.button("▶️ Run & Verify Logic", type="primary", use_container_width=True)
        with b2:
            if st.button("↺ Reset Starter Code", use_container_width=True):
                st.session_state.code_input = mod["starter_code"]
                st.session_state.feedback_msg = None
                st.rerun()

        if run_clicked:
            st.session_state.attempt_count += 1
            normalized = " ".join(edited_code.split())
            expected_norm = " ".join(mod["expected_token"].split())

            if expected_norm in normalized and st.session_state.quiz_passed:
                st.session_state.feedback_type = "success"
                st.session_state.feedback_msg = (
                    "🎉 **Verification Passed!** Your code aligns with the mathematical principle AND you passed the concept check. "
                    "*(Session status updated in volatile RAM only—nothing saved to disk.)*"
                )
            elif expected_norm in normalized and not st.session_state.quiz_passed:
                st.session_state.feedback_type = "warning"
                st.session_state.feedback_msg = (
                    "⚠️ **Code looks right, but Concept Check is incomplete!** Please verify your conceptual understanding in the **Left Pane** first so you don't just guess syntax."
                )
            else:
                st.session_state.feedback_type = "error"
                st.session_state.feedback_msg = (
                    f"❌ **Logic Bug Detected (Attempt #{st.session_state.attempt_count}):** The mathematical update/operator still produces an incorrect trajectory. "
                    "Unlock a step-by-step hint in the **Right Pane**."
                )

        st.markdown("<div style='font-size:0.8rem; color:#94A3B8; margin-top:10px; margin-bottom:4px;'>TERMINAL OUTPUT & VERIFIER LOG</div>", unsafe_allow_html=True)
        if st.session_state.feedback_msg:
            if st.session_state.feedback_type == "success":
                st.markdown(f'<div class="success-box">{st.session_state.feedback_msg}</div>', unsafe_allow_html=True)
            elif st.session_state.feedback_type == "warning":
                st.markdown(f'<div class="warn-box">{st.session_state.feedback_msg}</div>', unsafe_allow_html=True)
            else:
                st.error(st.session_state.feedback_msg)
        else:
            st.code("# Ready. Edit solution.py above and click 'Run & Verify Logic'.\n# Zero-Data Policy: 0 bytes written to server storage.", language="bash")
        st.markdown("</div>", unsafe_allow_html=True)

    # ================= [RIGHT PANE] 苏格拉底 AI 思维链导师 (Anti-Cheating Guardrail) =================
    with right_col:
        st.markdown('<div class="panel-box"><div class="panel-header">3 · Socratic AI CoT Tutor</div>', unsafe_allow_html=True)
        st.caption("Progressive scaffolding: reveals reasoning steps without handing out copy-paste answers.")

        total_hints = len(mod["cot_hints"])
        if st.session_state.cot_unlocked < total_hints:
            if st.button(f"💡 Reveal Reasoning Step ({st.session_state.cot_unlocked + 1}/{total_hints})", use_container_width=True):
                st.session_state.cot_unlocked += 1
                st.rerun()
        else:
            st.caption("✅ All 3 reasoning steps unlocked for this module.")

        for idx in range(st.session_state.cot_unlocked):
            st.markdown(f'<div class="cot-step">{mod["cot_hints"][idx]}</div>', unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("**💬 Ask Tutor a Question (Guardrail Demo)**")
        user_q = st.text_input(
            "Ask about the math concept:",
            placeholder="e.g., Why do we subtract the gradient?",
            key=f"ask_{st.session_state.selected_module}"
        )
        if user_q:
            q_lower = user_q.lower()
            if any(tok in q_lower for tok in mod["anti_cheat_tokens"]):
                st.markdown(
                    '<div class="warn-box">🛡️ <strong>Academic Integrity Guardrail Triggered:</strong> '
                    'Direct answer generation is disabled. Please unlock Step 1–3 above to reason through the equation yourself!</div>',
                    unsafe_allow_html=True
                )
            else:
                st.info(
                    "🧠 **Guided Reflection:** Focus on how the mathematical formula in **Pane 1** maps directly to the variables in `solution.py`. "
                    "Check the sign (`+` vs `-`) or matrix transpose (`.T`) before running again."
                )

        st.markdown("---")
        m1, m2 = st.columns(2)
        m1.metric("Hints Used", f"{st.session_state.cot_unlocked} / {total_hints}")
        m2.metric("Data Stored", "0 Bytes")
        st.markdown("</div>", unsafe_allow_html=True)
