"""
pages/embed_search.py
──────────────────────
Step 5: Embed chunks and store in ChromaDB (background thread + live log)
Step 6: Semantic / ANN / keyword search over the vector DB
"""

import json
import time
import streamlit as st

from utils.vectordb import submit_embed_job, poll_job, do_search


def _step_pill(num: int, label: str):
    st.markdown(f"""
    <div class="step-pill">
      <div class="step-num">{num}</div>
      <div class="step-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


# ─── Step 5: Embed & Store ─────────────────────────────────────────

def page_embed():
    _step_pill(5, "Embed & Store")
    st.markdown("### Convert text chunks to vectors and store in ChromaDB")

    pages = st.session_state.get("extracted_pages", [])
    if not pages:
        st.warning("No extracted text found — complete Step 3 first.")
        return

    # ── Config summary ────────────────────────────────────────────
    embed_model = st.session_state.embed_model
    model_name  = (
        st.session_state.st_model
        if embed_model == "sentence-transformers"
        else st.session_state.ollama_model
    )
    from utils.chunker import build_chunks
    total_est = sum(
        len(build_chunks(
            [p],
            st.session_state.chunk_method,
            st.session_state.chunk_size,
            st.session_state.chunk_overlap,
            "x",
        ))
        for p in pages
    )

    st.markdown(f"""
    <div class="config-card">
      <div class="cfg-label">Configuration Summary</div>
      <div class="cfg-row">
        🧠 <b>Embedding:</b> {embed_model}
           &nbsp;—&nbsp; <code>{model_name}</code><br>
        ✂️ <b>Chunking:</b> {st.session_state.chunk_method}
           &nbsp;|&nbsp; size&nbsp;=&nbsp;<code>{st.session_state.chunk_size}</code>
           &nbsp;|&nbsp; overlap&nbsp;=&nbsp;<code>{st.session_state.chunk_overlap}</code><br>
        💾 <b>Storage:</b> <code>{st.session_state.db_path}</code>
           &nbsp;/&nbsp; <code>{st.session_state.collection_name}</code><br>
        📄 <b>Pages:</b> {len(pages)}
           &nbsp;|&nbsp; <b>Est. chunks:</b> ~{total_est}
      </div>
    </div>
    """, unsafe_allow_html=True)

    status = st.session_state.embed_status

    # ── DONE ──────────────────────────────────────────────────────
    if status == "done":
        cnt = st.session_state.embed_count
        st.markdown(f"""
        <div class="card card-success">
          <span style="color:#4ade80;font-weight:700">✅ Done!</span>
          &nbsp; <span style="color:#dde3f5">{cnt} chunks stored in
          <code>{st.session_state.collection_name}</code>.</span>
        </div>
        """, unsafe_allow_html=True)

        # Show the final log
        logs = st.session_state.get("embed_final_logs", [])
        if logs:
            with st.expander("📋  Full embed log", expanded=False):
                st.markdown(
                    f'<div class="log-box">{chr(10).join(logs)}</div>',
                    unsafe_allow_html=True,
                )

        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            if st.button("← Back", key="back_to4_done"):
                st.session_state.step = 4; st.rerun()
        with c2:
            if st.button("Next → Search", key="to_step6_done"):
                st.session_state.step = 6; st.rerun()
        with c3:
            if st.button("↺ Re-embed", key="re_embed"):
                st.session_state.embed_status  = "idle"
                st.session_state.embed_job_id  = None
                st.rerun()
        return

    # ── ERROR ─────────────────────────────────────────────────────
    if status == "error":
        st.error(f"Embedding failed: {st.session_state.embed_error}")
        logs = st.session_state.get("embed_final_logs", [])
        if logs:
            with st.expander("📋  Error log"):
                st.markdown(
                    f'<div class="log-box">{chr(10).join(logs)}</div>',
                    unsafe_allow_html=True,
                )
        if st.button("↺ Retry", key="retry_embed"):
            st.session_state.embed_status = "idle"
            st.session_state.embed_job_id = None
            st.rerun()
        return

    # ── RUNNING — poll the background thread ──────────────────────
    if status == "running":
        job_id = st.session_state.embed_job_id
        state, payload = poll_job(job_id)

        if state == "done":
            chunks, col, stored = payload
            st.session_state.chunks           = chunks
            st.session_state.collection       = col
            st.session_state.embed_count      = stored
            st.session_state.embed_status     = "done"
            from utils.vectordb import get_job_logs
            st.session_state.embed_final_logs = get_job_logs(job_id)
            st.rerun()
            return

        if state == "error":
            logs = payload
            st.session_state.embed_status     = "error"
            st.session_state.embed_error      = logs[-1] if logs else "Unknown error"
            st.session_state.embed_final_logs = logs
            st.rerun()
            return

        # Still running — show live log
        logs    = payload          # list[str] appended by the worker
        elapsed = time.time() - st.session_state.get("embed_start_time", time.time())

        st.markdown(f"""
        <div class="card" style="text-align:center;padding:1.5rem;margin-bottom:0.8rem">
          <div style="font-family:'Syne',sans-serif;font-size:1.1rem;font-weight:700;
                      color:#f5a623;margin-bottom:0.4rem">
            ⬡ Embedding in progress…
          </div>
          <div style="font-size:0.78rem;color:#7a80a0">
            Running on background thread — page stays responsive.<br>
            Elapsed: {elapsed:.0f}s
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Live status log
        if logs:
            log_html = "\n".join(logs[-30:])   # show last 30 lines
            st.markdown("<div class='section-header'>What's happening</div>", unsafe_allow_html=True)
            st.markdown(
                f'<div class="log-box" id="logbox">{log_html}</div>',
                unsafe_allow_html=True,
            )

        # Auto-refresh every 1 s
        time.sleep(1)
        st.rerun()
        return

    # ── IDLE — launch button ──────────────────────────────────────
    if st.session_state.collection is not None:
        try:
            cnt = st.session_state.collection.count()
            st.markdown(f"""
            <div class="card card-success" style="margin-bottom:1rem">
              <span style="color:#4ade80">Already embedded</span>
              <span style="color:#b8c0d8"> — {cnt} chunks stored.
              Press below to re-embed with current settings.</span>
            </div>
            """, unsafe_allow_html=True)
        except Exception:
            pass

    st.markdown("""
    <div class="card" style="font-size:0.8rem;color:#b8c0d8;margin-bottom:1.2rem">
      <b style="color:#dde3f5">What happens when you click Embed:</b><br>
      1. Text is split into chunks using your chosen strategy<br>
      2. The embedding model is loaded (HuggingFace Hub download on first run)<br>
      3. Each chunk is converted to a vector<br>
      4. All vectors are stored in ChromaDB on disk<br><br>
      <span style="color:#7a80a0">Progress is shown in a live log below the button.</span>
    </div>
    """, unsafe_allow_html=True)

    if st.button("⬡  Embed & Store in ChromaDB", key="do_embed"):
        job_id = submit_embed_job(
            pages=pages,
            method=st.session_state.chunk_method,
            chunk_size=st.session_state.chunk_size,
            chunk_overlap=st.session_state.chunk_overlap,
            pdf_name=st.session_state.pdf_name or "doc",
            model_type=st.session_state.embed_model,
            st_model=st.session_state.st_model,
            ollama_url=st.session_state.ollama_url,
            ollama_model=st.session_state.ollama_model,
            collection_name=st.session_state.collection_name,
            db_path=st.session_state.db_path,
        )
        st.session_state.embed_job_id     = job_id
        st.session_state.embed_status     = "running"
        st.session_state.embed_start_time = time.time()
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, _ = st.columns([1, 1, 4])
    with c1:
        if st.button("← Back", key="back_to4"):
            st.session_state.step = 4; st.rerun()
    with c2:
        if st.button("Next → Search", key="to_step6"):
            st.session_state.step = 6; st.rerun()


# ─── Step 6: Search ────────────────────────────────────────────────

def page_search():
    _step_pill(6, "Search Vector Database")
    st.markdown("### Query your embedded knowledge base")

    col = st.session_state.get("collection")
    if col is None:
        st.warning("No collection found — complete Step 5 first.")
        return

    try:
        total = col.count()
    except Exception:
        st.error("Collection is unavailable.")
        return

    st.markdown(f"""
    <div class="stat-row">
      <div class="stat-box">
        <div class="stat-val">{total}</div>
        <div class="stat-lbl">Chunks in DB</div>
      </div>
      <div class="stat-box">
        <div class="stat-val" style="font-size:1rem">{st.session_state.collection_name}</div>
        <div class="stat-lbl">Collection</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Search options ────────────────────────────────────────────
    with st.expander("⚙️  Search Options", expanded=True):
        c1, c2, c3 = st.columns(3)

        with c1:
            search_type = st.selectbox(
                "Search type",
                ["semantic", "ann", "keyword"],
                index=["semantic", "ann", "keyword"].index(st.session_state.search_type),
                key="srch_type",
            )
            st.session_state.search_type = search_type

        with c2:
            top_k = st.slider(
                "Chunks to retrieve (k)",
                min_value=1,
                max_value=min(20, total),
                value=min(st.session_state.top_k, total),
                key="srch_topk",
            )
            st.session_state.top_k = top_k

        with c3:
            pages_list = sorted(set(
                ch.metadata["page"]
                for ch in st.session_state.get("chunks", [])
            ))
            filter_options = ["All pages"] + [f"Page {p}" for p in pages_list]
            page_filter = st.selectbox("Filter by page", filter_options, key="srch_page_filter")

        descs = {
            "semantic": "Cosine similarity on embeddings. Best for conceptual / paraphrase queries.",
            "ann":      "Approximate Nearest Neighbor — same as semantic via ChromaDB's HNSW index.",
            "keyword":  "Filters chunks containing the exact query string, then ranks by similarity.",
        }
        st.markdown(
            f'<div style="font-size:0.72rem;color:#7a80a0;margin-top:0.3rem">'
            f'{descs[search_type]}</div>',
            unsafe_allow_html=True,
        )

    # ── Query input ───────────────────────────────────────────────
    st.markdown("<div class='section-header'>Query</div>", unsafe_allow_html=True)
    query = st.text_input(
        "Query",
        placeholder="e.g. What is the main conclusion of this document?",
        label_visibility="collapsed",
        key="srch_query_input",
    )

    c1, _ = st.columns([1, 5])
    with c1:
        search_btn = st.button("🔍  Search", key="do_search")

    if search_btn:
        if not query.strip():
            st.warning("Please type a query first.")
        else:
            try:
                filter_page = None
                if page_filter != "All pages":
                    filter_page = int(page_filter.split("Page ")[1])
                with st.spinner("Searching…"):
                    results = do_search(col, query.strip(), search_type, top_k, filter_page)
                st.session_state.search_results = results
            except Exception as exc:
                st.error(f"Search error: {exc}")

    # ── Results ───────────────────────────────────────────────────
    results = st.session_state.get("search_results", [])
    if results:
        st.markdown(
            f"<div class='section-header'>{len(results)} Results</div>",
            unsafe_allow_html=True,
        )
        for rank, r in enumerate(results, 1):
            meta      = r["metadata"]
            score_pct = int(r["score"] * 100)
            s_color   = "#4ade80" if score_pct >= 70 else "#f5a623" if score_pct >= 40 else "#f87171"
            st.markdown(f"""
            <div class="result-card">
              <div class="result-rank">#{rank}</div>
              <div class="result-meta">
                📄 {meta.get('pdf_name','?')} &nbsp;·&nbsp;
                Page {meta.get('page','?')} &nbsp;·&nbsp;
                Chunk {meta.get('chunk_index','?')} &nbsp;·&nbsp;
                {meta.get('source','?')} &nbsp;·&nbsp;
                <span style="color:{s_color};font-weight:700">{score_pct}% match</span>
                &nbsp; <span style="color:#7a80a0">(dist {r['distance']})</span>
              </div>
              <div class="result-text">{r['text']}</div>
            </div>
            """, unsafe_allow_html=True)

        st.download_button(
            "⬇  Download results as JSON",
            data=json.dumps(results, indent=2),
            file_name="search_results.json",
            mime="application/json",
        )

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("← Back to Embed", key="back_to5"):
        st.session_state.step = 5; st.rerun()