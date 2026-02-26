"""
ui/styles.py — All global CSS for VecDock.
Call inject_css() once after st.set_page_config().
"""

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:ital,wght@0,300;0,400;0,500;1,300&family=Syne:wght@400;600;700;800&display=swap');

/* ═══════════════════════════════════════
   TOKENS
═══════════════════════════════════════ */
:root {
  --bg:           #0d0f14;
  --surface:      #151820;
  --surface2:     #1c2030;
  --surface3:     #232840;
  --border:       #2e3450;
  --border-lt:    #3d4468;
  --accent:       #f5a623;
  --accent-dim:   rgba(245,166,35,0.18);
  --text:         #e8edf8;
  --text-body:    #b8c0d8;
  --text-dim:     #8890b0;
  --text-code:    #f0c57a;
  --success:      #4ade80;
  --danger:       #f87171;
  --radius:       10px;
}

/* ═══════════════════════════════════════
   BASE RESET
═══════════════════════════════════════ */
html, body, [class*="css"] {
  font-family: 'DM Mono', monospace !important;
  background-color: var(--bg) !important;
  color: var(--text-body) !important;
}

/* Hide Streamlit chrome — keep header VISIBLE so sidebar toggle works */
#MainMenu, footer { visibility: hidden; }
.stDeployButton   { display: none !important; }

/* Make the header bar blend into the dark background */
header[data-testid="stHeader"] {
  background-color: var(--bg) !important;
  border-bottom: 1px solid var(--border) !important;
}

/* ── Sidebar collapse/expand arrow (shown when sidebar is closed) ──
   This element lives INSIDE the header — that's why hiding the header
   was hiding it. We keep header visible and just style this button. */
[data-testid="collapsedControl"] {
  background: var(--accent) !important;
  border-radius: 0 8px 8px 0 !important;
  border: none !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  visibility: visible !important;
  opacity: 1 !important;
  min-width: 32px !important;
  height: 36px !important;
  padding: 0 6px !important;
  cursor: pointer !important;
  transition: background 0.15s !important;
}
[data-testid="collapsedControl"]:hover {
  background: #ffc04a !important;
}
[data-testid="collapsedControl"] svg {
  fill: #000 !important;
  color: #000 !important;
  width: 18px !important;
  height: 18px !important;
}

/* ═══════════════════════════════════════
   APP HEADER
═══════════════════════════════════════ */
.app-header {
  padding: 1.4rem 0 1rem;
  border-bottom: 1px solid var(--border);
  margin-bottom: 1.5rem;
}
.app-header h1 {
  font-family: 'Syne', sans-serif !important;
  font-weight: 800; font-size: 1.8rem;
  letter-spacing: -0.02em;
  color: var(--accent) !important;
  margin: 0;
}

/* ═══════════════════════════════════════
   STEP PILL
═══════════════════════════════════════ */
.step-pill {
  display: inline-flex; align-items: center; gap: 8px;
  background: var(--surface2); border: 1px solid var(--border);
  border-radius: 999px; padding: 4px 14px 4px 4px;
  margin-bottom: 1.2rem;
}
.step-num {
  width: 26px; height: 26px; border-radius: 50%;
  background: var(--accent); color: #000;
  font-weight: 700; font-size: 0.75rem;
  display: inline-flex; align-items: center; justify-content: center;
}
.step-label {
  font-family: 'Syne', sans-serif !important;
  font-size: 0.85rem; font-weight: 600;
  letter-spacing: 0.05em; text-transform: uppercase;
  color: var(--text);
}

/* ═══════════════════════════════════════
   CARDS
═══════════════════════════════════════ */
.card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.2rem 1.4rem; margin-bottom: 1rem;
  color: var(--text-body);
}
.card b, .card strong { color: var(--text) !important; }
.card code {
  background: var(--accent-dim); color: var(--text-code) !important;
  padding: 1px 6px; border-radius: 4px; font-size: 0.85em;
}
.card-accent  { border-left: 3px solid var(--accent); }
.card-success { border-left: 3px solid var(--success); }
.card-muted   { opacity: 0.5; }

/* Config summary card (Step 5) */
.config-card {
  background: var(--surface2);
  border: 1px solid var(--border);
  border-left: 3px solid var(--accent);
  border-radius: var(--radius);
  padding: 1.1rem 1.4rem; margin-bottom: 1.2rem;
}
.config-card .cfg-label {
  font-family: 'Syne', sans-serif;
  font-size: 0.64rem; font-weight: 700;
  letter-spacing: 0.12em; text-transform: uppercase;
  color: var(--text-dim);
  border-bottom: 1px solid var(--border);
  padding-bottom: 0.4rem; margin-bottom: 0.8rem;
}
.config-card .cfg-row {
  font-size: 0.82rem; color: var(--text-body); line-height: 2.1;
}
.config-card .cfg-row b { color: var(--text) !important; }
.config-card code {
  background: var(--accent-dim); color: var(--text-code);
  padding: 1px 7px; border-radius: 4px; font-size: 0.82em;
}

/* Embed log */
.log-box {
  background: #090b10; border: 1px solid var(--border);
  border-radius: 8px; padding: 0.9rem 1rem;
  font-size: 0.76rem; line-height: 1.9; max-height: 320px;
  overflow-y: auto; color: #c8d4f0; white-space: pre-wrap;
  font-family: 'DM Mono', monospace;
}
.log-box::-webkit-scrollbar { width: 4px; }
.log-box::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }

/* ═══════════════════════════════════════
   STAT ROW
═══════════════════════════════════════ */
.stat-row { display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 1rem; }
.stat-box {
  background: var(--surface2); border: 1px solid var(--border);
  border-radius: 8px; padding: 0.7rem 1.2rem;
  flex: 1; min-width: 100px;
}
.stat-val {
  font-family: 'Syne', sans-serif !important;
  font-size: 1.5rem; font-weight: 700; color: var(--accent);
}
.stat-lbl {
  font-size: 0.7rem; color: var(--text-dim);
  text-transform: uppercase; letter-spacing: 0.08em;
}

/* ═══════════════════════════════════════
   TEXT BLOCK
═══════════════════════════════════════ */
.text-block {
  background: var(--surface2); border: 1px solid var(--border);
  border-radius: 6px; padding: 0.9rem 1rem;
  font-size: 0.78rem; line-height: 1.7;
  white-space: pre-wrap; max-height: 280px;
  overflow-y: auto; color: var(--text-body);
}
.text-block::-webkit-scrollbar { width: 4px; }
.text-block::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }

/* ═══════════════════════════════════════
   SECTION HEADER
═══════════════════════════════════════ */
.section-header {
  font-family: 'Syne', sans-serif !important;
  font-size: 0.68rem; font-weight: 700;
  letter-spacing: 0.13em; text-transform: uppercase;
  color: var(--text-dim);
  margin: 1.2rem 0 0.5rem;
  padding-bottom: 0.3rem;
  border-bottom: 1px solid var(--border);
}

/* ═══════════════════════════════════════
   BADGES
═══════════════════════════════════════ */
.badge {
  display: inline-block; padding: 2px 10px;
  border-radius: 999px; font-size: 0.68rem;
  font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em;
}
.badge-ok  { background: #143324; color: #4ade80; }
.badge-warn{ background: #3d2408; color: #f5a623; }
.badge-err { background: #3d0f0f; color: #f87171; }

/* ═══════════════════════════════════════
   RESULT CARD
═══════════════════════════════════════ */
.result-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1rem 1.2rem; margin-bottom: 0.8rem; position: relative;
}
.result-rank {
  position: absolute; top: 0.8rem; right: 0.8rem;
  background: var(--accent); color: #000;
  font-weight: 700; font-size: 0.7rem;
  border-radius: 4px; padding: 2px 8px;
}
.result-meta { font-size: 0.68rem; color: var(--text-dim); margin-bottom: 0.5rem; }
.result-text { font-size: 0.8rem; line-height: 1.7; color: var(--text-body); }

/* ═══════════════════════════════════════
   BUTTONS
═══════════════════════════════════════ */
.stButton > button {
  background: var(--accent) !important; color: #000 !important;
  border: none !important;
  font-family: 'Syne', sans-serif !important;
  font-weight: 700 !important; letter-spacing: 0.04em !important;
  border-radius: 8px !important; padding: 0.5rem 1.2rem !important;
  transition: opacity 0.15s, box-shadow 0.15s !important;
}
.stButton > button:hover {
  opacity: 0.85 !important;
  box-shadow: 0 2px 12px rgba(245,166,35,0.35) !important;
}
.stButton > button:disabled {
  background: var(--surface3) !important;
  color: var(--text-dim) !important;
  opacity: 0.5 !important;
  box-shadow: none !important;
}

.stDownloadButton > button {
  background: var(--surface2) !important;
  color: var(--text-body) !important;
  border: 1px solid var(--border-lt) !important;
  font-size: 0.8rem !important;
}
.stDownloadButton > button:hover {
  border-color: var(--accent) !important;
  color: var(--accent) !important;
}

/* ═══════════════════════════════════════
   INPUTS / SELECT
═══════════════════════════════════════ */
div[data-testid="stSelectbox"] > div,
div[data-testid="stNumberInput"] > div input,
div[data-testid="stTextInput"] > div input,
div[data-testid="stTextArea"] textarea {
  background: var(--surface2) !important;
  border-color: var(--border-lt) !important;
  color: var(--text) !important;
  border-radius: 6px !important;
  font-family: 'DM Mono', monospace !important;
}

/* ═══════════════════════════════════════
   SLIDER — SURGICAL FIX
   Old rule painted ALL divs orange.
   New: reset → track → filled → thumb only.
═══════════════════════════════════════ */
div[data-testid="stSlider"] [data-baseweb="slider"] * {
  background: transparent !important;
  box-shadow: none !important;
}
/* Empty track rail */
div[data-testid="stSlider"] [data-baseweb="slider"] > div > div:first-child {
  background: var(--surface3) !important;
  height: 5px !important; border-radius: 5px !important;
}
/* Filled portion */
div[data-testid="stSlider"] [data-baseweb="slider"] > div > div:first-child > div:first-child {
  background: var(--accent) !important;
  height: 5px !important; border-radius: 5px !important;
}
/* Thumb */
div[data-testid="stSlider"] [role="slider"] {
  background: var(--accent) !important;
  border: 2px solid var(--bg) !important;
  border-radius: 50% !important;
  width: 18px !important; height: 18px !important; top: -7px !important;
  box-shadow: 0 0 0 3px rgba(245,166,35,0.3) !important;
}
div[data-testid="stSlider"] [role="slider"]:hover {
  box-shadow: 0 0 0 5px rgba(245,166,35,0.4) !important;
}
div[data-testid="stSlider"] span,
div[data-testid="stSlider"] p { color: var(--text-body) !important; font-size: 0.75rem !important; }

/* ═══════════════════════════════════════
   LABELS
═══════════════════════════════════════ */
label, .stSelectbox label, .stTextInput label,
.stSlider label, .stNumberInput label, .stCheckbox label {
  color: var(--text-dim) !important;
  font-size: 0.72rem !important;
  text-transform: uppercase !important;
  letter-spacing: 0.09em !important;
}

/* ═══════════════════════════════════════
   TABS
═══════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
  background: var(--surface) !important;
  border-bottom: 1px solid var(--border) !important;
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important; color: var(--text-dim) !important;
  font-family: 'Syne', sans-serif !important;
  font-size: 0.78rem !important; font-weight: 600 !important;
  letter-spacing: 0.05em !important;
  border-radius: 0 !important; padding: 0.6rem 1.2rem !important;
}
.stTabs [aria-selected="true"] {
  color: var(--accent) !important;
  border-bottom: 2px solid var(--accent) !important;
}

/* ═══════════════════════════════════════
   EXPANDERS
═══════════════════════════════════════ */
div[data-testid="stExpander"] {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important; border-radius: 8px !important;
}
div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p {
  color: var(--text-body) !important; font-size: 0.82rem !important;
}
div[data-testid="stExpander"] summary:hover { color: var(--text) !important; }

/* ═══════════════════════════════════════
   MISC WIDGETS
═══════════════════════════════════════ */
.stProgress > div > div > div { background: var(--accent) !important; }

div[data-testid="stFileUploader"] {
  background: var(--surface2) !important;
  border: 2px dashed var(--border-lt) !important;
  border-radius: var(--radius) !important;
}
div[data-testid="stFileUploader"]:hover { border-color: var(--accent) !important; }
div[data-testid="stFileUploader"] span,
div[data-testid="stFileUploader"] p { color: var(--text-body) !important; }

div.stAlert { background: var(--surface2) !important; border-radius: 8px !important; }
div.stAlert p { color: var(--text-body) !important; }

/* ═══════════════════════════════════════
   SIDEBAR
═══════════════════════════════════════ */
section[data-testid="stSidebar"] {
  background: var(--surface) !important;
  border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] div  { color: var(--text-body); }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3   { color: var(--text) !important; }

/* Sidebar nav items */
.sb-item {
  display: flex; align-items: center; gap: 10px;
  padding: 0.55rem 0.8rem; border-radius: 6px;
  margin-bottom: 3px; border: 1px solid transparent;
}
.sb-item.active { background: rgba(245,166,35,0.13); border-color: rgba(245,166,35,0.35); }
.sb-item.done   { background: rgba(74,222,128,0.08); border-color: rgba(74,222,128,0.25); }
.sb-item.locked { opacity: 0.32; }

.sb-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.dot-active { background: var(--accent); box-shadow: 0 0 7px var(--accent); }
.dot-done   { background: var(--success); }
.dot-locked { background: var(--border); }

.sb-lbl {
  font-family: 'Syne', sans-serif;
  font-size: 0.78rem; font-weight: 600; color: var(--text-body);
}
.sb-item.active .sb-lbl { color: var(--accent); }
.sb-item.done   .sb-lbl { color: #6eefab; }
.sb-item.locked .sb-lbl { color: var(--text-dim); }

/* Sidebar collapse button (inside open sidebar) */
section[data-testid="stSidebar"] button[kind="header"],
section[data-testid="stSidebar"] [data-testid="baseButton-header"] {
  background: var(--surface3) !important;
  color: var(--text-body) !important;
  border-radius: 6px !important;
  border: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] button[kind="header"]:hover,
section[data-testid="stSidebar"] [data-testid="baseButton-header"]:hover {
  background: var(--accent-dim) !important;
  color: var(--accent) !important;
  border-color: var(--accent) !important;
}
section[data-testid="stSidebar"] button[kind="header"] svg,
section[data-testid="stSidebar"] [data-testid="baseButton-header"] svg {
  fill: currentColor !important;
}

</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)