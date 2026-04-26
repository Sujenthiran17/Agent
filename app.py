import io
import csv
import random
import streamlit as st
from utils.pdf_processor import extract_text
from utils.llm_helper import (
    check_api_key,
    generate_revision_plan,
    generate_flashcards,
    generate_quiz,
    chat_with_notes,
)

# ─────────────────────────────────────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="StudyForge",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&family=DM+Mono:wght@400;500&display=swap');

*, html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    box-sizing: border-box;
}

/* ── Root palette ── */
:root {
    --bg:       #0e0f11;
    --surface:  #16181c;
    --surface2: #1d2027;
    --border:   #2a2d35;
    --accent:   #e8ff47;
    --accent2:  #47ffc4;
    --text:     #f0f0ee;
    --muted:    #6b7280;
    --red:      #ff4d6d;
    --green:    #47ffc4;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] .stMarkdown { color: var(--text); }
[data-testid="stSidebarContent"] { padding: 1.5rem 1.2rem; }

/* ── Logo mark ── */
.logo {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 1.8rem;
}
.logo-mark {
    width: 34px; height: 34px;
    background: var(--accent);
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem; font-weight: 700; color: #000;
}
.logo-text {
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text);
    letter-spacing: -0.02em;
}

/* ── Section label ── */
.section-label {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    margin: 1.4rem 0 0.6rem;
}

/* ── Status pill ── */
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.28rem 0.75rem;
    border-radius: 100px;
    font-size: 0.72rem;
    font-weight: 600;
    margin-bottom: 1rem;
}
.status-ok   { background: rgba(71,255,196,0.12); color: var(--green); border: 1px solid rgba(71,255,196,0.25); }
.status-warn { background: rgba(232,255,71,0.10); color: var(--accent); border: 1px solid rgba(232,255,71,0.25); }
.status-err  { background: rgba(255,77,109,0.12); color: var(--red);   border: 1px solid rgba(255,77,109,0.25); }

/* ── Doc stats box ── */
.doc-stats {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.9rem 1rem;
    margin-top: 0.5rem;
}
.doc-stats .ds-row {
    display: flex; justify-content: space-between;
    align-items: center;
    font-size: 0.82rem;
    color: var(--muted);
    padding: 0.2rem 0;
}
.doc-stats .ds-val { color: var(--accent); font-weight: 600; font-family: 'DM Mono', monospace; }

/* ── Slider / select overrides ── */
.stSlider [data-testid="stMarkdownContainer"] p { color: var(--text) !important; }
[data-testid="stSlider"] { padding: 0.2rem 0; }
.stSelectbox label, .stTextInput label { color: var(--muted) !important; font-size: 0.82rem; }

/* ── Page header ── */
.page-header {
    margin-bottom: 2rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid var(--border);
}
.page-header .eyebrow {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 0.4rem;
}
.page-header h1 {
    font-size: 2rem;
    font-weight: 700;
    color: var(--text);
    margin: 0 0 0.4rem;
    letter-spacing: -0.03em;
    line-height: 1.15;
}
.page-header p { color: var(--muted); font-size: 0.95rem; margin: 0; }

/* ── Stat cards ── */
.stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.8rem;
    margin-bottom: 2rem;
}
.stat-item {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1rem 1.2rem;
}
.stat-item .s-val {
    font-size: 1.6rem;
    font-weight: 700;
    color: var(--accent);
    font-family: 'DM Mono', monospace;
    letter-spacing: -0.02em;
}
.stat-item .s-label {
    font-size: 0.75rem;
    color: var(--muted);
    margin-top: 0.15rem;
    font-weight: 500;
}

/* ── Content card ── */
.content-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}

/* ── Empty state ── */
.empty-state {
    text-align: center;
    padding: 4rem 2rem;
}
.empty-state .es-icon {
    font-size: 2.5rem;
    margin-bottom: 0.8rem;
    opacity: 0.4;
}
.empty-state h3 {
    font-size: 1rem;
    font-weight: 600;
    color: var(--text);
    margin: 0 0 0.4rem;
}
.empty-state p {
    font-size: 0.85rem;
    color: var(--muted);
    margin: 0;
    max-width: 300px;
    margin: 0 auto;
}

/* ── Flashcard ── */
.flashcard-wrap {
    position: relative;
    border-radius: 14px;
    padding: 2.5rem 2rem 2rem;
    min-height: 200px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    margin: 1rem 0;
    overflow: hidden;
}
.fc-front {
    background: var(--surface2);
    border: 1px solid var(--border);
}
.fc-back {
    background: #141f15;
    border: 1px solid rgba(71,255,196,0.2);
}
.fc-accent-bar {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--accent);
}
.fc-back .fc-accent-bar { background: var(--accent2); }
.fc-label {
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 1rem;
}
.fc-back .fc-label { color: var(--accent2); }
.fc-topic {
    position: absolute;
    top: 1rem; right: 1.2rem;
    font-size: 0.68rem;
    font-weight: 600;
    color: var(--muted);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 100px;
    padding: 0.2rem 0.6rem;
}
.fc-question {
    font-size: 1.15rem;
    font-weight: 600;
    color: var(--text);
    line-height: 1.55;
}
.fc-answer {
    font-size: 1rem;
    color: rgba(240,240,238,0.85);
    line-height: 1.65;
}
.fc-counter {
    text-align: center;
    font-size: 0.78rem;
    color: var(--muted);
    font-family: 'DM Mono', monospace;
    margin-bottom: 0.5rem;
}

/* ── Quiz ── */
.quiz-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.2rem;
}
.quiz-meta {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.6rem;
}
.quiz-q {
    font-size: 1.1rem;
    font-weight: 600;
    color: var(--text);
    line-height: 1.5;
}
.result-box {
    border-radius: 8px;
    padding: 0.85rem 1rem;
    font-size: 0.9rem;
    font-weight: 600;
    margin-top: 0.8rem;
}
.result-correct { background: rgba(71,255,196,0.08); border: 1px solid rgba(71,255,196,0.25); color: var(--green); }
.result-wrong   { background: rgba(255,77,109,0.08); border: 1px solid rgba(255,77,109,0.25); color: var(--red); }
.explanation {
    background: var(--surface2);
    border-left: 3px solid var(--accent);
    border-radius: 0 8px 8px 0;
    padding: 0.7rem 1rem;
    font-size: 0.88rem;
    color: var(--muted);
    margin-top: 0.6rem;
    line-height: 1.55;
}

/* ── Score ── */
.score-display {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 2.5rem;
    text-align: center;
    margin-bottom: 1.5rem;
}
.score-display .big-num {
    font-size: 4rem;
    font-weight: 700;
    color: var(--accent);
    font-family: 'DM Mono', monospace;
    line-height: 1;
}
.score-display .grade {
    font-size: 1rem;
    color: var(--muted);
    margin-top: 0.5rem;
}

/* ── Chat ── */
.chat-container { display: flex; flex-direction: column; gap: 0.8rem; margin-bottom: 1rem; }
.bubble {
    max-width: 78%;
    padding: 0.85rem 1.1rem;
    border-radius: 12px;
    font-size: 0.92rem;
    line-height: 1.6;
}
.bubble-user {
    background: var(--accent);
    color: #000;
    font-weight: 500;
    border-radius: 12px 12px 4px 12px;
    align-self: flex-end;
    margin-left: auto;
}
.bubble-ai {
    background: var(--surface2);
    border: 1px solid var(--border);
    color: var(--text);
    border-radius: 12px 12px 12px 4px;
    align-self: flex-start;
}

/* ── Quick prompts ── */
.qp-btn {
    display: inline-block;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 0.45rem 0.9rem;
    font-size: 0.82rem;
    color: var(--muted);
    cursor: pointer;
    margin: 0.2rem;
    transition: all 0.15s;
}

/* ── Buttons ── */
.stButton > button {
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    transition: all 0.15s !important;
    border: 1px solid var(--border) !important;
    background: var(--surface2) !important;
    color: var(--text) !important;
}
.stButton > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    background: rgba(232,255,71,0.06) !important;
}
[data-testid="baseButton-primary"] {
    background: var(--accent) !important;
    color: #000 !important;
    border-color: var(--accent) !important;
}
[data-testid="baseButton-primary"]:hover {
    background: #d4eb30 !important;
    color: #000 !important;
}

/* ── Progress bar ── */
.stProgress > div > div > div > div {
    background: var(--accent) !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: transparent;
    border-bottom: 1px solid var(--border);
    padding-bottom: 0;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0 !important;
    font-weight: 600;
    font-size: 0.88rem;
    color: var(--muted) !important;
    padding: 0.55rem 1.1rem !important;
    border: none !important;
    background: transparent !important;
}
.stTabs [aria-selected="true"] {
    background: var(--surface) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-bottom: 1px solid var(--surface) !important;
}

/* ── Text inputs ── */
.stTextInput > div > div > input, .stTextArea textarea {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus, .stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(232,255,71,0.12) !important;
}
.stSelectbox > div { background: var(--surface2) !important; border: 1px solid var(--border) !important; border-radius: 8px !important; }

/* ── Divider ── */
hr { border-color: var(--border) !important; margin: 1.2rem 0 !important; }

/* ── Expander ── */
.streamlit-expanderHeader {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
}

/* ── Hide Streamlit branding ── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Session State
# ─────────────────────────────────────────────────────────────────────────────
defaults = {
    "extracted_text": "",
    "processed_file_name": "",
    "revision_plan": "",
    "flashcards": [],
    "fc_index": 0,
    "fc_show_answer": False,
    "quiz_questions": [],
    "quiz_index": 0,
    "quiz_answers": {},
    "quiz_submitted": {},
    "quiz_done": False,
    "chat_history": [],
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

api_ready = check_api_key()

# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="logo">
        <div class="logo-mark">SF</div>
        <span class="logo-text">StudyForge</span>
    </div>
    """, unsafe_allow_html=True)

    # API Key status
    if api_ready:
        st.markdown('<span class="status-pill status-ok">● AI Connected</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-pill status-err">● GROQ_API_KEY not set</span>', unsafe_allow_html=True)
        st.caption("Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")

    st.markdown('<div class="section-label">Upload</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "PDF or TXT",
        type=["pdf", "txt"],
        label_visibility="collapsed",
        help="Upload your notes, syllabus, or textbook chapter.",
    )
    if uploaded_file:
        if st.session_state.processed_file_name != uploaded_file.name:
            with st.spinner("Reading file…"):
                try:
                    text = extract_text(uploaded_file)
                    if text:
                        st.session_state.extracted_text = text
                        st.session_state.processed_file_name = uploaded_file.name
                        # reset content
                        for key in ["revision_plan", "flashcards", "quiz_questions", "chat_history"]:
                            st.session_state[key] = "" if key == "revision_plan" else []
                        for key in ["fc_index", "quiz_index"]:
                            st.session_state[key] = 0
                        for key in ["fc_show_answer", "quiz_done"]:
                            st.session_state[key] = False
                        for key in ["quiz_answers", "quiz_submitted"]:
                            st.session_state[key] = {}
                        st.markdown(f'<span class="status-pill status-ok">● {uploaded_file.name}</span>', unsafe_allow_html=True)
                    else:
                        st.error("Could not extract text.")
                except Exception as e:
                    st.error(str(e))
        else:
            st.markdown(f'<span class="status-pill status-ok">● {uploaded_file.name}</span>', unsafe_allow_html=True)

    if st.session_state.extracted_text:
        words = len(st.session_state.extracted_text.split())
        chars = len(st.session_state.extracted_text)
        st.markdown(f"""
        <div class="doc-stats">
            <div class="ds-row"><span>Words</span><span class="ds-val">{words:,}</span></div>
            <div class="ds-row"><span>Characters</span><span class="ds-val">{chars:,}</span></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-label">Settings</div>', unsafe_allow_html=True)
    num_days      = st.slider("Plan days", 1, 7, 3)
    num_cards     = st.slider("Flashcards", 5, 20, 10)
    num_questions = st.slider("Quiz questions", 3, 15, 5)
    difficulty    = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
    focus_area    = st.text_input("Focus area", placeholder="e.g. neural networks")

# ─────────────────────────────────────────────────────────────────────────────
# Main content
# ─────────────────────────────────────────────────────────────────────────────
if not st.session_state.extracted_text:
    st.markdown("""
    <div class="page-header">
        <div class="eyebrow">StudyForge</div>
        <h1>Turn notes into<br>knowledge.</h1>
        <p>Upload a PDF or TXT file from the sidebar to begin.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    for col, icon, title, desc in [
        (c1, "📅", "Revision Plan", "Multi-day study schedule tailored to your material"),
        (c2, "🃏", "Flashcards", "Active recall cards with topics and answers"),
        (c3, "🎯", "Quiz", "MCQ quiz with explanations and scoring"),
        (c4, "💬", "Chat", "Ask questions grounded in your notes"),
    ]:
        with col:
            st.markdown(f"""
            <div class="content-card">
                <div style="font-size:1.4rem;margin-bottom:0.5rem">{icon}</div>
                <div style="font-size:0.88rem;font-weight:600;color:var(--text);margin-bottom:0.3rem">{title}</div>
                <div style="font-size:0.78rem;color:var(--muted)">{desc}</div>
            </div>
            """, unsafe_allow_html=True)
    st.stop()

if not api_ready:
    st.warning("⚠️ `GROQ_API_KEY` is not configured. Add it to `.env` and restart Streamlit.")
    st.stop()

# Stats bar
fc_count = len(st.session_state.flashcards)
qz_count = len(st.session_state.quiz_questions)
correct = sum(
    1 for i, q in enumerate(st.session_state.quiz_questions)
    if st.session_state.quiz_submitted.get(i) and st.session_state.quiz_answers.get(i) == q["correct"]
)
words = len(st.session_state.extracted_text.split())

st.markdown(f"""
<div class="stats-grid">
    <div class="stat-item"><div class="s-val">{words:,}</div><div class="s-label">Words loaded</div></div>
    <div class="stat-item"><div class="s-val">{fc_count}</div><div class="s-label">Flashcards</div></div>
    <div class="stat-item"><div class="s-val">{qz_count}</div><div class="s-label">Quiz questions</div></div>
    <div class="stat-item"><div class="s-val">{f"{correct}/{qz_count}" if qz_count else "—"}</div><div class="s-label">Quiz score</div></div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["📅  Revision Plan", "🃏  Flashcards", "🎯  Quiz", "💬  Chat"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Revision Plan
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    col_btn, col_dl = st.columns([5, 1])
    with col_btn:
        if st.button(f"Generate {num_days}-day revision plan", type="primary", use_container_width=True):
            with st.spinner("Crafting your plan…"):
                try:
                    st.session_state.revision_plan = generate_revision_plan(
                        st.session_state.extracted_text, num_days, focus_area
                    )
                except Exception as e:
                    st.error(str(e))
    with col_dl:
        if st.session_state.revision_plan:
            st.download_button(
                "Export .md",
                data=st.session_state.revision_plan.encode(),
                file_name="revision_plan.md",
                mime="text/markdown",
                use_container_width=True,
            )

    if st.session_state.revision_plan:
        st.markdown('<div class="content-card">', unsafe_allow_html=True)
        st.markdown(st.session_state.revision_plan)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="es-icon">📅</div>
            <h3>No plan generated yet</h3>
            <p>Click the button above to create a personalised revision plan from your notes.</p>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Flashcards
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    if st.button(f"Generate {num_cards} flashcards", type="primary", use_container_width=True):
        with st.spinner("Generating flashcards…"):
            try:
                cards = generate_flashcards(st.session_state.extracted_text, num_cards)
                if cards:
                    st.session_state.flashcards = cards
                    st.session_state.fc_index = 0
                    st.session_state.fc_show_answer = False
                else:
                    st.error("No flashcards returned. Try again.")
            except Exception as e:
                st.error(str(e))

    cards = st.session_state.flashcards
    if cards:
        idx = st.session_state.fc_index
        card = cards[idx]
        showing = st.session_state.fc_show_answer

        st.markdown(f'<div class="fc-counter">{idx + 1} / {len(cards)}</div>', unsafe_allow_html=True)
        st.progress((idx + 1) / len(cards))

        topic_html = f'<span class="fc-topic">{card.get("topic", "")}</span>' if card.get("topic") else ""
        if showing:
            st.markdown(f"""
            <div class="flashcard-wrap fc-back">
                <div class="fc-accent-bar"></div>
                {topic_html}
                <div class="fc-label">Answer</div>
                <div class="fc-answer">{card.get("answer", "")}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="flashcard-wrap fc-front">
                <div class="fc-accent-bar"></div>
                {topic_html}
                <div class="fc-label">Question</div>
                <div class="fc-question">{card.get("question", "")}</div>
            </div>
            """, unsafe_allow_html=True)

        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            if st.button("← Prev", use_container_width=True, disabled=(idx == 0)):
                st.session_state.fc_index -= 1
                st.session_state.fc_show_answer = False
                st.rerun()
        with c2:
            if st.button("↺ First", use_container_width=True):
                st.session_state.fc_index = 0
                st.session_state.fc_show_answer = False
                st.rerun()
        with c3:
            flip_lbl = "Show question" if showing else "Reveal answer"
            if st.button(flip_lbl, use_container_width=True):
                st.session_state.fc_show_answer = not st.session_state.fc_show_answer
                st.rerun()
        with c4:
            if st.button("⇌ Shuffle", use_container_width=True):
                random.shuffle(st.session_state.flashcards)
                st.session_state.fc_index = 0
                st.session_state.fc_show_answer = False
                st.rerun()
        with c5:
            if st.button("Next →", use_container_width=True, disabled=(idx == len(cards) - 1)):
                st.session_state.fc_index += 1
                st.session_state.fc_show_answer = False
                st.rerun()

        st.divider()
        csv_buf = io.StringIO()
        csv.DictWriter(csv_buf, fieldnames=["topic", "question", "answer"]).writeheader()
        csv.DictWriter(csv_buf, fieldnames=["topic", "question", "answer"]).writerows(cards)
        st.download_button("Export flashcards (CSV)", data=csv_buf.getvalue(), file_name="flashcards.csv", mime="text/csv")
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="es-icon">🃏</div>
            <h3>No flashcards yet</h3>
            <p>Generate cards to practice active recall on your material.</p>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Quiz
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    if st.button(f"Generate {num_questions}-question {difficulty} quiz", type="primary", use_container_width=True):
        with st.spinner("Building quiz…"):
            try:
                qs = generate_quiz(st.session_state.extracted_text, num_questions, difficulty)
                if qs:
                    st.session_state.quiz_questions = qs
                    st.session_state.quiz_index = 0
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = {}
                    st.session_state.quiz_done = False
                else:
                    st.error("No questions returned. Try again.")
            except Exception as e:
                st.error(str(e))

    qs = st.session_state.quiz_questions
    if qs:
        if not st.session_state.quiz_done:
            qi = st.session_state.quiz_index
            total = len(qs)
            q = qs[qi]

            st.markdown(f"**{qi + 1} of {total}**")
            st.progress(qi / total)

            st.markdown(f"""
            <div class="quiz-card">
                <div class="quiz-meta">Question {qi + 1} · {difficulty}</div>
                <div class="quiz-q">{q["question"]}</div>
            </div>
            """, unsafe_allow_html=True)

            selected = st.radio("", options=q["options"], key=f"q_{qi}", label_visibility="collapsed")
            submitted = st.session_state.quiz_submitted.get(qi, False)

            if not submitted:
                if st.button("Submit answer", type="primary", use_container_width=True):
                    st.session_state.quiz_answers[qi] = selected
                    st.session_state.quiz_submitted[qi] = True
                    st.rerun()
            else:
                user_ans = st.session_state.quiz_answers.get(qi, "")
                correct_ans = q["correct"]
                if user_ans == correct_ans:
                    st.markdown('<div class="result-box result-correct">✓ Correct</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="result-box result-wrong">✗ Incorrect — {correct_ans}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="explanation"><strong>Explanation:</strong> {q.get("explanation","")}</div>', unsafe_allow_html=True)

                if qi < total - 1:
                    if st.button("Next question →", use_container_width=True):
                        st.session_state.quiz_index += 1
                        st.rerun()
                else:
                    if st.button("See final score", type="primary", use_container_width=True):
                        st.session_state.quiz_done = True
                        st.rerun()
        else:
            total = len(qs)
            correct_count = sum(
                1 for i, q in enumerate(qs)
                if st.session_state.quiz_answers.get(i) == q["correct"]
            )
            pct = int((correct_count / total) * 100) if total else 0
            grade = "Excellent" if pct >= 80 else ("Good job" if pct >= 60 else "Keep studying")

            st.markdown(f"""
            <div class="score-display">
                <div class="big-num">{pct}%</div>
                <div class="grade">{correct_count}/{total} correct · {grade}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("**Answer review**")
            for i, q in enumerate(qs):
                user_ans = st.session_state.quiz_answers.get(i, "Not answered")
                icon = "✓" if user_ans == q["correct"] else "✗"
                with st.expander(f"{icon}  Q{i+1}: {q['question'][:75]}…"):
                    st.markdown(f"**Your answer:** {user_ans}")
                    st.markdown(f"**Correct:** {q['correct']}")
                    st.markdown(f"**Explanation:** {q.get('explanation','')}")

            if st.button("Retake quiz", use_container_width=True):
                st.session_state.quiz_index = 0
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = {}
                st.session_state.quiz_done = False
                st.rerun()
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="es-icon">🎯</div>
            <h3>No quiz yet</h3>
            <p>Generate a quiz to test your understanding of the material.</p>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Chat
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("**Ask your notes anything**")
    st.caption("All answers are grounded in your uploaded material.")

    if st.session_state.chat_history:
        bubbles = ""
        for msg in st.session_state.chat_history:
            cls = "bubble-user" if msg["role"] == "user" else "bubble-ai"
            bubbles += f'<div class="bubble {cls}">{msg["content"]}</div>'
        st.markdown(f'<div class="chat-container">{bubbles}</div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="empty-state" style="padding:2rem">
            <div class="es-icon">💬</div>
            <h3>No messages yet</h3>
            <p>Try "Summarise the key topics" or "Explain X in simple terms"</p>
        </div>
        """, unsafe_allow_html=True)

    quick_prompts = ["Summarise the key topics", "What are the most important concepts?", "Give me 3 key facts"]
    qp_cols = st.columns(3)
    for col, prompt in zip(qp_cols, quick_prompts):
        with col:
            if st.button(prompt, use_container_width=True, key=f"qp_{prompt}"):
                with st.spinner("Thinking…"):
                    try:
                        reply = chat_with_notes(st.session_state.extracted_text, prompt, st.session_state.chat_history)
                        st.session_state.chat_history += [{"role": "user", "content": prompt}, {"role": "assistant", "content": reply}]
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))

    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input("Message", placeholder="Ask something about your notes…", label_visibility="collapsed")
        c_send, c_clear = st.columns([5, 1])
        with c_send:
            send = st.form_submit_button("Send", use_container_width=True, type="primary")
        with c_clear:
            clear = st.form_submit_button("Clear", use_container_width=True)

    if send and user_input.strip():
        with st.spinner("Thinking…"):
            try:
                reply = chat_with_notes(st.session_state.extracted_text, user_input, st.session_state.chat_history)
                st.session_state.chat_history += [{"role": "user", "content": user_input}, {"role": "assistant", "content": reply}]
                st.rerun()
            except Exception as e:
                st.error(str(e))

    if clear:
        st.session_state.chat_history = []
        st.rerun()
