import streamlit as st
import time
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="InsightForge · Multi-Agent Research Assistant",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #e5e7eb;
}

.stApp {
    background: #000000;
    background-image:
        radial-gradient(circle at 90% 0%, rgba(99,102,241,0.10) 0%, transparent 50%),
        radial-gradient(circle at 0% 100%, rgba(16,185,129,0.08) 0%, transparent 50%);
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2.5rem 3rem; max-width: 1280px; }

/* ── Top bar ── */
.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1.2rem 1.8rem;
    background: #111111;
    border-radius: 14px;
    border: 1px solid #2a2a2a;
    box-shadow: 0 1px 3px rgba(0,0,0,0.4);
    margin-bottom: 1.5rem;
}
.topbar-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
    color: #f3f4f6;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.topbar-title span {
    color: #6366f1;
}
.topbar-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.08em;
    background: #eef2ff;
    color: #6366f1;
    padding: 0.35rem 0.8rem;
    border-radius: 20px;
    border: 1px solid #c7d2fe;
}

/* ── Intro strip ── */
.intro-strip {
    background: #111111;
    border: 1px solid #2a2a2a;
    border-radius: 14px;
    padding: 1.8rem 2.2rem;
    margin-bottom: 1.5rem;
    color: #f3f4f6;
}
.intro-strip h2 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.6rem;
    font-weight: 600;
    margin: 0 0 0.4rem;
    color: #f3f4f6;
}
.intro-strip p {
    font-size: 0.92rem;
    color: #9ca3af;
    margin: 0;
    line-height: 1.6;
    max-width: 680px;
}

/* ── Pipeline strip (horizontal, top of page) ── */
.pipeline-row {
    display: flex;
    gap: 0.9rem;
    margin-bottom: 1.5rem;
}
.pl-card {
    flex: 1;
    background: #111111;
    border: 1px solid #2a2a2a;
    border-top: 4px solid #3a3a3a;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    box-shadow: 0 1px 2px rgba(0,0,0,0.3);
    transition: border-color 0.3s, background 0.3s;
}
.pl-card.active {
    border-top-color: #6366f1;
    background: #15172e;
}
.pl-card.done {
    border-top-color: #10b981;
    background: #0f1f1a;
}
.pl-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    font-weight: 500;
    color: #9ca3af;
    background: #1f1f1f;
    border-radius: 6px;
    padding: 0.12rem 0.45rem;
    display: inline-block;
    margin-bottom: 0.4rem;
}
.pl-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.92rem;
    font-weight: 600;
    color: #f3f4f6;
    margin-bottom: 0.2rem;
}
.pl-desc {
    font-size: 0.78rem;
    color: #9ca3af;
    line-height: 1.4;
    margin-bottom: 0.4rem;
}
.pl-status {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem;
    letter-spacing: 0.06em;
}
.pl-waiting { color: #9ca3af; }
.pl-running { color: #6366f1; }
.pl-done    { color: #10b981; }

/* ── Input panel (full width) ── */
.input-panel {
    background: #111111;
    border: 1px solid #2a2a2a;
    border-radius: 14px;
    padding: 1.8rem 2.2rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.4);
}

/* Ensure caret/cursor is visible in text input */
.stTextInput > div > div > input {
    background: #1a1a1a !important;
    border: 1.5px solid #3a3a3a !important;
    border-radius: 8px !important;
    color: #f3f4f6 !important;
    caret-color: #6366f1 !important;
    -webkit-text-fill-color: #f3f4f6 !important;
    opacity: 1 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.95rem !important;
    padding: 0.7rem 1rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.15) !important;
}
.stTextInput > div > div > input::placeholder {
    color: #6b7280 !important;
    opacity: 1 !important;
}
.stTextInput > label {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.7rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: #9ca3af !important;
    font-weight: 500 !important;
}

/* ── Button ── */
.stButton > button {
    background: #6366f1 !important;
    color: #ffffff !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.7rem 2rem !important;
    cursor: pointer !important;
    transition: background 0.15s, transform 0.1s !important;
}
.stButton > button:hover {
    background: #4f46e5 !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ── Example chips ── */
.chip-row {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    flex-wrap: wrap;
    margin-top: 0.9rem;
}
.chip {
    background: #1a1a1a;
    border: 1px solid #3a3a3a;
    border-radius: 20px;
    padding: 0.3rem 0.9rem;
    font-size: 0.78rem;
    color: #d1d5db;
    font-family: 'Inter', sans-serif;
}
.chip-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    color: #6b7280;
    letter-spacing: 0.1em;
    margin-right: 0.3rem;
}

/* ── Result / report panels ── */
.section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.25rem;
    font-weight: 700;
    color: #f3f4f6;
    margin: 1.8rem 0 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.raw-panel {
    background: #111111;
    border: 1px solid #2a2a2a;
    border-radius: 10px;
    padding: 1.4rem 1.6rem;
}
.raw-panel-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #9ca3af;
    margin-bottom: 0.8rem;
}
.raw-content {
    font-size: 0.88rem;
    line-height: 1.7;
    color: #d1d5db;
    white-space: pre-wrap;
}

.report-card {
    background: #111111;
    border: 1px solid #3a3a6a;
    border-radius: 14px;
    padding: 1.8rem 2.2rem;
    margin-top: 0.8rem;
    box-shadow: 0 2px 8px rgba(99,102,241,0.08);
    color: #e5e7eb;
}
.feedback-card {
    background: #111111;
    border: 1px solid #2a4a3a;
    border-radius: 14px;
    padding: 1.8rem 2.2rem;
    margin-top: 0.8rem;
    box-shadow: 0 2px 8px rgba(16,185,129,0.08);
    color: #e5e7eb;
}
.card-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 1rem;
    padding-bottom: 0.7rem;
    border-bottom: 1px solid #2a2a2a;
}
.card-label.indigo { color: #818cf8; }
.card-label.green  { color: #34d399; }

details summary {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.74rem !important;
    color: #6b7280 !important;
    letter-spacing: 0.08em !important;
}

.footer-note {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #6b7280;
    text-align: center;
    margin-top: 2.5rem;
    letter-spacing: 0.06em;
}

/* ── Global markdown text (reports, critic feedback, warnings) ── */
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown h1,
.stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown strong {
    color: #e5e7eb !important;
}
.stAlert, .stAlert p {
    color: #f3f4f6 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Helper: render a pipeline step card (horizontal layout) ───────────────────
def pipeline_card(num: str, title: str, state: str, desc: str = ""):
    status_map = {
        "waiting": ("WAITING", "pl-waiting"),
        "running": ("● IN PROGRESS", "pl-running"),
        "done":    ("✓ COMPLETE", "pl-done"),
    }
    label, cls = status_map.get(state, ("", ""))
    card_cls = {"running": "active", "done": "done"}.get(state, "")
    st.markdown(f"""
    <div class="pl-card {card_cls}">
        <div class="pl-num">{num}</div>
        <div class="pl-title">{title}</div>
        <div class="pl-desc">{desc}</div>
        <div class="pl-status {cls}">{label}</div>
    </div>
    """, unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
for key in ("results", "running", "done"):
    if key not in st.session_state:
        st.session_state[key] = {} if key == "results" else False


# ── Top bar ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="topbar">
    <div class="topbar-title">🧭 Insight<span>Forge</span></div>
    <div class="topbar-badge">MULTI-AGENT PIPELINE</div>
</div>
""", unsafe_allow_html=True)

# ── Intro strip ──────────────────────────────────────────────────────────────
st.markdown("""
<div class="intro-strip">
    <h2>Autonomous Research Assistant</h2>
    <p>
        Enter any topic below and four coordinated agents — a web searcher, a content
        reader, a report writer, and a quality critic — will work together to turn it
        into a structured, well-sourced research brief. Track each agent's progress
        live in the pipeline below.
    </p>
</div>
""", unsafe_allow_html=True)


# ── Input panel (full width) ──────────────────────────────────────────────────
st.markdown('<div class="input-panel">', unsafe_allow_html=True)
input_col, button_col = st.columns([4, 1])
with input_col:
    topic = st.text_input(
        "Enter Research Topic",
        placeholder="e.g. Quantum computing breakthroughs in 2026",
        key="topic_input",
        label_visibility="visible",
    )
with button_col:
    st.markdown('<div style="height: 1.6rem;"></div>', unsafe_allow_html=True)
    run_btn = st.button("Start Research →", use_container_width=True)

# Example chips
examples = ["LLM agents 2026", "CRISPR gene editing", "Fusion energy progress"]
chips_html = '<div class="chip-row"><span class="chip-label">TRY</span>'
for ex in examples:
    chips_html += f'<span class="chip">{ex}</span>'
chips_html += '</div>'
st.markdown(chips_html, unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)


# ── Pipeline status (horizontal row, below input) ─────────────────────────────
st.markdown('<div class="section-title">⚙️ Pipeline Status</div>', unsafe_allow_html=True)

r = st.session_state.results

def s(step):
    if not r:
        return "waiting"
    steps = ["search", "reader", "writer", "critic"]
    if step in r:
        return "done"
    if st.session_state.running:
        for k in steps:
            if k not in r:
                return "running" if k == step else "waiting"
    return "waiting"

st.markdown('<div class="pipeline-row">', unsafe_allow_html=True)
pcol1, pcol2, pcol3, pcol4 = st.columns(4)
with pcol1:
    pipeline_card("01", "Search Agent", s("search"), "Gathers recent web information")
with pcol2:
    pipeline_card("02", "Reader Agent", s("reader"), "Scrapes & extracts deep content")
with pcol3:
    pipeline_card("03", "Writer Chain", s("writer"), "Drafts the full research report")
with pcol4:
    pipeline_card("04", "Critic Chain", s("critic"), "Reviews & scores the report")
st.markdown('</div>', unsafe_allow_html=True)


# ── Run pipeline ──────────────────────────────────────────────────────────────
if run_btn:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.results = {}
        st.session_state.running = True
        st.session_state.done = False
        st.rerun()

if st.session_state.running and not st.session_state.done:
    results = {}
    topic_val = st.session_state.topic_input

    # ── Step 1: Search ──
    with st.spinner("Searching the web…"):
        search_agent = build_search_agent()
        sr = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]
        })
        results["search"] = sr["messages"][-1].content
        st.session_state.results = dict(results)

    # ── Step 2: Reader ──
    with st.spinner("Reading top resources…"):
        reader_agent = build_reader_agent()
        rr = reader_agent.invoke({
            "messages": [("user",
                f"Based on the following search results about '{topic_val}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{results['search'][:800]}"
            )]
        })
        results["reader"] = rr["messages"][-1].content
        st.session_state.results = dict(results)

    # ── Step 3: Writer ──
    with st.spinner("Drafting the report…"):
        research_combined = (
            f"SEARCH RESULTS:\n{results['search']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
        )
        results["writer"] = writer_chain.invoke({
            "topic": topic_val,
            "research": research_combined
        })
        st.session_state.results = dict(results)

    # ── Step 4: Critic ──
    with st.spinner("Reviewing the report…"):
        results["critic"] = critic_chain.invoke({
            "report": results["writer"]
        })
        st.session_state.results = dict(results)

    st.session_state.running = False
    st.session_state.done = True
    st.rerun()


# ── Results display ───────────────────────────────────────────────────────────
r = st.session_state.results

if r:
    st.markdown('<div class="section-title">📊 Results</div>', unsafe_allow_html=True)

    # Raw outputs in expanders
    if "search" in r:
        with st.expander("🔍 View raw search results", expanded=False):
            st.markdown(f'<div class="raw-panel"><div class="raw-panel-title">Search Agent Output</div>'
                        f'<div class="raw-content">{r["search"]}</div></div>', unsafe_allow_html=True)

    if "reader" in r:
        with st.expander("📄 View scraped content", expanded=False):
            st.markdown(f'<div class="raw-panel"><div class="raw-panel-title">Reader Agent Output</div>'
                        f'<div class="raw-content">{r["reader"]}</div></div>', unsafe_allow_html=True)

    # Final report
    if "writer" in r:
        st.markdown("""
        <div class="report-card">
            <div class="card-label indigo">📝 Research Report</div>
        """, unsafe_allow_html=True)
        st.markdown(r["writer"])
        st.markdown("</div>", unsafe_allow_html=True)

        st.download_button(
            label="Download Report (.md)",
            data=r["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
        )

    # Critic feedback
    if "critic" in r:
        st.markdown("""
        <div class="feedback-card">
            <div class="card-label green">✅ Quality Review</div>
        """, unsafe_allow_html=True)
        st.markdown(r["critic"])
        st.markdown("</div>", unsafe_allow_html=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer-note">
    InsightForge · Multi-Agent Research Pipeline · Built with Streamlit & LangChain
</div>
""", unsafe_allow_html=True)