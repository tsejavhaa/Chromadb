"""
app.py  —  VecDock entry point
════════════════════════════════
Run:
    pip install streamlit pdfplumber pypdf chromadb sentence-transformers pymupdf
    streamlit run app.py

File layout:
    app.py                     ← this file (entry point + routing)
    utils/
        pdf_utils.py           ← PDF page count, render, text extraction
        chunker.py             ← text chunking strategies + Chunk dataclass
        vectordb.py            ← embedding, ChromaDB, search, background worker
    ui/
        styles.py              ← all CSS
        sidebar.py             ← sidebar navigation
    pages/
        upload_preview.py      ← Step 1 (upload) + Step 2 (PDF reader)
        extract_configure.py   ← Step 3 (extract text) + Step 4 (configure)
        embed_search.py        ← Step 5 (embed) + Step 6 (search)
"""

import logging
import concurrent.futures

import streamlit as st

# ── Silence Tornado WebSocket noise ──────────────────────────────
logging.basicConfig(level=logging.WARNING)
for _lg in ("tornado.websocket", "tornado.iostream", "asyncio"):
    logging.getLogger(_lg).setLevel(logging.ERROR)

# ── Page config  (must be first Streamlit call) ───────────────────
st.set_page_config(
    page_title="VecDock · PDF Vector DB",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────
from ui.styles  import inject_css
inject_css()

# ── Session state defaults ────────────────────────────────────────
DEFAULTS: dict = {
    "step":             1,
    "pdf_bytes":        None,
    "pdf_name":         None,
    "chunks":           [],
    "collection":       None,
    "collection_name":  "pdf_docs",
    "db_path":          "./chroma_db",
    "embed_model":      "sentence-transformers",
    "st_model":         "all-MiniLM-L6-v2",
    "ollama_url":       "http://localhost:11434",
    "ollama_model":     "nomic-embed-text",
    "chunk_size":       500,
    "chunk_overlap":    50,
    "chunk_method":     "sentence",
    "search_type":      "semantic",
    "top_k":            5,
    "search_results":   [],
    "preview_page_num": 1,
    # background embed job
    "embed_job_id":     None,
    "embed_status":     "idle",   # idle | running | done | error
    "embed_error":      None,
    "embed_count":      0,
    "embed_start_time": 0.0,
    "embed_final_logs": [],
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Imports (after session state so modules can use st.cache_resource) ──
from utils.vectordb             import _job_store
from ui.sidebar                 import sidebar_nav
from pages.upload_preview       import page_upload, page_preview
from pages.extract_configure    import page_extract, page_configure
from pages.embed_search         import page_embed, page_search


# ── App header ────────────────────────────────────────────────────
def _header():
    st.markdown("""
    <div class="app-header">
      <h1>⬡ VecDock
        <span style="font-weight:400;font-size:1rem;color:#7a80a0;">
          — PDF → Vector Database
        </span>
      </h1>
    </div>
    """, unsafe_allow_html=True)


# ── Main router ───────────────────────────────────────────────────
def main():
    sidebar_nav(DEFAULTS, _job_store)
    _header()

    step = st.session_state.step
    {
        1: page_upload,
        2: page_preview,
        3: page_extract,
        4: page_configure,
        5: page_embed,
        6: page_search,
    }.get(step, page_upload)()


if __name__ == "__main__":
    main()