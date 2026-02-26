"""
pages/extract_configure.py
───────────────────────────
Step 3: Extract text from PDF, show per-page preview
Step 4: Configure embedding model, chunking strategy, storage path
"""

import streamlit as st
from utils.pdf_utils import extract_text
from utils.chunker  import build_chunks


def _step_pill(num: int, label: str):
    st.markdown(f"""
    <div class="step-pill">
      <div class="step-num">{num}</div>
      <div class="step-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


# ─── Step 3: Extract Text ──────────────────────────────────────────

def page_extract():
    _step_pill(3, "Extract Text")
    st.markdown("### Review extracted text")
    st.markdown(
        "<div style='color:#7a80a0;font-size:0.82rem;margin-bottom:1rem'>"
        "Check for missing content, garbled characters, or pages that "
        "need OCR. Empty pages are flagged automatically.</div>",
        unsafe_allow_html=True,
    )

    pdf_bytes = st.session_state.get("pdf_bytes")
    if not pdf_bytes:
        st.warning("No PDF loaded — go back to Step 1.")
        return

    # Extract on demand, cache in session state
    if "extracted_pages" not in st.session_state:
        with st.spinner("Extracting text from all pages…"):
            pages = extract_text(pdf_bytes)
            st.session_state["extracted_pages"] = pages
    else:
        pages = st.session_state["extracted_pages"]

    if not pages:
        st.error("Text extraction failed. Install pdfplumber: `pip install pdfplumber`")
        return

    # ── Stats ──────────────────────────────────────────────────────
    total_chars = sum(len(p["text"]) for p in pages)
    ocr_pages   = sum(1 for p in pages if p["source"] == "ocr")
    empty_pages = sum(1 for p in pages if not p["text"].strip())

    st.markdown(f"""
    <div class="stat-row">
      <div class="stat-box">
        <div class="stat-val">{len(pages)}</div>
        <div class="stat-lbl">Pages</div>
      </div>
      <div class="stat-box">
        <div class="stat-val">{total_chars:,}</div>
        <div class="stat-lbl">Total chars</div>
      </div>
      <div class="stat-box">
        <div class="stat-val">{ocr_pages}</div>
        <div class="stat-lbl">OCR pages</div>
      </div>
      <div class="stat-box">
        <div class="stat-val">{empty_pages}</div>
        <div class="stat-lbl">Empty pages</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div class='section-header'>Per-page text preview</div>", unsafe_allow_html=True)

    for pg in pages:
        chars    = len(pg["text"])
        src      = pg["source"]
        badge_cls = "badge-warn" if src == "ocr" else "badge-ok"
        empty_tag = '<span class="badge badge-err">EMPTY</span> ' if not pg["text"].strip() else ""
        summary  = f"{chars:,} chars" if pg["text"].strip() else "empty"

        with st.expander(f"Page {pg['page_num']}  —  {summary}  [{src}]"):
            st.markdown(
                f'<div style="margin-bottom:0.5rem">'
                f'{empty_tag}<span class="badge {badge_cls}">{src.upper()}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if pg["text"].strip():
                st.markdown(
                    f'<div class="text-block">{pg["text"]}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="card card-muted" style="font-size:0.78rem;'
                    'color:#7a80a0">No text found on this page.</div>',
                    unsafe_allow_html=True,
                )

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, _ = st.columns([1, 1, 4])
    with c1:
        if st.button("← Back", key="back_to2"):
            st.session_state.step = 2; st.rerun()
    with c2:
        if st.button("Next → Configure", key="to_step4"):
            st.session_state.step = 4; st.rerun()


# ─── Step 4: Configure ─────────────────────────────────────────────

def page_configure():
    _step_pill(4, "Configure Embedding")
    st.markdown("### Set up embedding model, chunking & storage")

    tabs = st.tabs(["🧠  Embedding Model", "✂️  Chunking", "💾  Storage"])

    # ── Tab 1: Embedding ─────────────────────────────────────────
    with tabs[0]:
        st.markdown("<div class='section-header'>Embedding Provider</div>", unsafe_allow_html=True)

        embed_choice = st.selectbox(
            "Provider",
            ["sentence-transformers", "ollama"],
            index=0 if st.session_state.embed_model == "sentence-transformers" else 1,
            key="cfg_embed_choice",
        )
        st.session_state.embed_model = embed_choice

        if embed_choice == "sentence-transformers":
            st.markdown("""
            <div class="card" style="margin-top:0.5rem;font-size:0.78rem;color:#b8c0d8">
              Runs locally. Models are downloaded automatically from HuggingFace Hub
              on first use, then cached on disk.
            </div>
            """, unsafe_allow_html=True)

            model_options = [
                "all-MiniLM-L6-v2",
                "all-MiniLM-L12-v2",
                "all-mpnet-base-v2",
                "paraphrase-multilingual-MiniLM-L12-v2",
                "BAAI/bge-small-en-v1.5",
            ]
            descs = {
                "all-MiniLM-L6-v2":  "Fast · 384-dim · Great general-purpose baseline (~90 MB)",
                "all-MiniLM-L12-v2": "Better quality than L6 · slightly larger (~120 MB)",
                "all-mpnet-base-v2": "High quality · 768-dim · slower (~420 MB)",
                "paraphrase-multilingual-MiniLM-L12-v2": "Multilingual · 50+ languages",
                "BAAI/bge-small-en-v1.5": "Strong retrieval benchmarks · small size",
            }
            cur = st.session_state.st_model
            idx = model_options.index(cur) if cur in model_options else 0
            chosen = st.selectbox("Model", model_options, index=idx, key="cfg_st_model")
            st.session_state.st_model = chosen
            st.markdown(
                f'<div class="card card-accent" style="font-size:0.78rem;color:#b8c0d8">'
                f'{descs.get(chosen, "")}</div>',
                unsafe_allow_html=True,
            )

        else:  # ollama
            st.markdown("""
            <div class="card" style="margin-top:0.5rem;font-size:0.78rem;color:#b8c0d8">
              Requires Ollama running locally.
              Pull the model first: <code>ollama pull nomic-embed-text</code>
            </div>
            """, unsafe_allow_html=True)
            st.session_state.ollama_url = st.text_input(
                "Ollama base URL",
                value=st.session_state.ollama_url,
                key="cfg_ollama_url",
            )
            ollama_models = ["nomic-embed-text", "mxbai-embed-large", "all-minilm"]
            cur = st.session_state.ollama_model
            idx = ollama_models.index(cur) if cur in ollama_models else 0
            st.session_state.ollama_model = st.selectbox(
                "Ollama model", ollama_models, index=idx, key="cfg_ollama_model"
            )

    # ── Tab 2: Chunking ──────────────────────────────────────────
    with tabs[1]:
        st.markdown("<div class='section-header'>Chunking Strategy</div>", unsafe_allow_html=True)

        methods = {
            "sentence":  "Sentence-aware — splits at sentence boundaries, fills up to chunk size.",
            "paragraph": "Paragraph-aware — groups whole paragraphs up to the chunk size.",
            "fixed":     "Fixed character window — simple rolling window, fastest.",
        }
        cur_method = st.session_state.chunk_method
        method = st.selectbox(
            "Method",
            list(methods.keys()),
            index=list(methods.keys()).index(cur_method),
            format_func=str.capitalize,
            key="cfg_chunk_method",
        )
        st.session_state.chunk_method = method
        st.markdown(
            f'<div class="card" style="font-size:0.78rem;color:#b8c0d8;margin-top:0.2rem">'
            f'{methods[method]}</div>',
            unsafe_allow_html=True,
        )

        st.markdown("<div class='section-header'>Size & Overlap</div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            chunk_size = st.slider(
                "Max chunk size (chars)", 100, 2000, st.session_state.chunk_size, 50,
                key="cfg_chunk_size",
            )
            st.session_state.chunk_size = chunk_size
        with c2:
            chunk_overlap = st.slider(
                "Overlap (chars)", 0, 400, st.session_state.chunk_overlap, 10,
                key="cfg_chunk_overlap",
            )
            st.session_state.chunk_overlap = chunk_overlap

        # Live preview
        pages = st.session_state.get("extracted_pages", [])
        if pages:
            sample = next((p for p in pages if p["text"].strip()), None)
            if sample:
                preview_cks = build_chunks([sample], method, chunk_size, chunk_overlap, "preview")
                total_est   = sum(
                    len(build_chunks([p], method, chunk_size, chunk_overlap, "x"))
                    for p in pages
                )
                st.markdown(f"""
                <div class="stat-row" style="margin-top:1rem">
                  <div class="stat-box">
                    <div class="stat-val">{len(preview_cks)}</div>
                    <div class="stat-lbl">Chunks (pg 1)</div>
                  </div>
                  <div class="stat-box">
                    <div class="stat-val">~{total_est}</div>
                    <div class="stat-lbl">Total est.</div>
                  </div>
                  <div class="stat-box">
                    <div class="stat-val">{chunk_size}</div>
                    <div class="stat-lbl">Max size</div>
                  </div>
                  <div class="stat-box">
                    <div class="stat-val">{chunk_overlap}</div>
                    <div class="stat-lbl">Overlap</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                with st.expander("Preview first 3 chunks from page 1"):
                    for i, ch in enumerate(preview_cks[:3]):
                        st.markdown(
                            f'<div style="font-size:0.75rem;color:#7a80a0;margin-bottom:4px">'
                            f'Chunk {i+1} · {ch.char_count} chars</div>',
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f'<div class="text-block">{ch.text[:500]}</div>',
                            unsafe_allow_html=True,
                        )
                        st.markdown("<br>", unsafe_allow_html=True)

    # ── Tab 3: Storage ───────────────────────────────────────────
    with tabs[2]:
        st.markdown("<div class='section-header'>ChromaDB Storage</div>", unsafe_allow_html=True)

        db_path = st.text_input(
            "Persist directory", value=st.session_state.db_path, key="cfg_db_path"
        )
        st.session_state.db_path = db_path

        col_name = st.text_input(
            "Collection name", value=st.session_state.collection_name, key="cfg_col_name"
        )
        st.session_state.collection_name = col_name

        st.markdown(f"""
        <div class="card" style="font-size:0.78rem;color:#b8c0d8;margin-top:0.5rem">
          ChromaDB will persist vectors at:<br>
          <code>{db_path}/{col_name}</code><br><br>
          The collection is recreated on each embed run — previous data is cleared.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, _ = st.columns([1, 1, 4])
    with c1:
        if st.button("← Back", key="back_to3"):
            st.session_state.step = 3; st.rerun()
    with c2:
        if st.button("Next → Embed & Store", key="to_step5"):
            st.session_state.step = 5; st.rerun()