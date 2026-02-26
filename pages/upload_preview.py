"""
pages/upload_preview.py
Step 1: Upload PDF
Step 2: Single-page PDF reader
"""

import streamlit as st
from utils.pdf_utils import get_pdf_page_count, render_single_page


def _step_pill(num: int, label: str):
    st.markdown(f"""
    <div class="step-pill">
      <div class="step-num">{num}</div>
      <div class="step-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


# ─── Step 1: Upload ────────────────────────────────────────────────

def page_upload():
    _step_pill(1, "Upload PDF")
    st.markdown("### Drop your PDF file below")
    st.markdown(
        "<div style='color:#8890b0;font-size:0.82rem;margin-bottom:1rem'>"
        "Supports text-based and scanned (image) PDFs. "
        "OCR is applied automatically for image-only pages.</div>",
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        label_visibility="collapsed",
        key="pdf_uploader",
    )

    if uploaded:
        pdf_bytes = uploaded.read()
        st.session_state.pdf_bytes = pdf_bytes
        st.session_state.pdf_name  = uploaded.name
        st.session_state.pop("extracted_pages", None)
        st.session_state.pop("pdf_total_pages", None)
        st.session_state.preview_page_num = 1

        size_kb = len(pdf_bytes) / 1024
        st.markdown(f"""
        <div class="card card-accent" style="margin-top:1rem">
          <div style="font-family:'Syne',sans-serif;font-weight:700;font-size:0.95rem;
                      color:#e8edf8;margin-bottom:0.4rem">✓ File loaded</div>
          <div style="font-size:0.8rem;color:#b8c0d8">📄 {uploaded.name}</div>
          <div style="font-size:0.72rem;color:#8890b0;margin-top:3px">{size_kb:.1f} KB</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        col1, _ = st.columns([1, 4])
        with col1:
            if st.button("Next → Preview PDF", key="to_step2"):
                st.session_state.step = 2
                st.rerun()
    else:
        st.markdown("""
        <div class="card card-muted" style="text-align:center;padding:2.5rem">
          <div style="font-size:2.5rem;margin-bottom:0.6rem">⬆</div>
          <div style="font-family:'Syne',sans-serif;font-weight:600;color:#e8edf8">
            No file selected
          </div>
          <div style="font-size:0.75rem;color:#8890b0;margin-top:0.3rem">
            Click above or drag a PDF onto the uploader
          </div>
        </div>
        """, unsafe_allow_html=True)


# ─── Step 2: PDF Preview ──────────────────────────────────────────

def page_preview():
    _step_pill(2, "Preview PDF")
    st.markdown("### Verify your PDF — one page at a time")
    st.markdown(
        "<div style='color:#8890b0;font-size:0.82rem;margin-bottom:1rem'>"
        "Use ◀ / ▶ to flip pages, or type a page number and press Enter.</div>",
        unsafe_allow_html=True,
    )

    pdf_bytes = st.session_state.get("pdf_bytes")
    if not pdf_bytes:
        st.warning("No PDF loaded — go back to Step 1.")
        return

    if "pdf_total_pages" not in st.session_state:
        with st.spinner("Opening PDF…"):
            st.session_state.pdf_total_pages = get_pdf_page_count(pdf_bytes)

    total = st.session_state.pdf_total_pages
    if total == 0:
        st.error("Could not read PDF. Install pymupdf: pip install pymupdf")
        return

    cur = st.session_state.preview_page_num

    # ── Stats row ──────────────────────────────────────────────────
    size_kb = len(pdf_bytes) // 1024
    fname   = st.session_state.get("pdf_name", "—")
    st.markdown(f"""
    <div class="stat-row">
      <div class="stat-box">
        <div class="stat-val">{total}</div>
        <div class="stat-lbl">Total pages</div>
      </div>
      <div class="stat-box">
        <div class="stat-val">{size_kb} KB</div>
        <div class="stat-lbl">File size</div>
      </div>
      <div class="stat-box" style="min-width:160px">
        <div class="stat-val" style="font-size:0.85rem;word-break:break-all">{fname}</div>
        <div class="stat-lbl">Filename</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Page navigator ─────────────────────────────────────────────
    #
    # KEY FIX: number_input has NO key= parameter.
    # When a keyed widget exists, Streamlit owns that slot in
    # session_state and raises an error if you try to write it.
    # Without a key, value=cur re-renders correctly every run
    # and the ◀/▶ buttons can freely update preview_page_num
    # without any state conflict.
    #
    _l, nav_col, _r = st.columns([2, 3, 2])
    with nav_col:
        c_prev, c_num, c_next = st.columns([1, 2, 1])

        with c_prev:
            prev_hit = st.button(
                "◀", key="prev_page",
                disabled=(cur <= 1),
                use_container_width=True,
                help="Previous page",
            )

        with c_num:
            # No key= — Streamlit won't lock session_state for this slot.
            # value=cur forces it to display the current page on every rerun.
            jumped = st.number_input(
                "Page",
                min_value=1,
                max_value=total,
                value=cur,          # always reflects the real current page
                step=1,
                # NO key= here — this is the critical fix
                label_visibility="collapsed",
            )

        with c_next:
            next_hit = st.button(
                "▶", key="next_page",
                disabled=(cur >= total),
                use_container_width=True,
                help="Next page",
            )

    # Handle all navigation AFTER widgets are rendered.
    # Buttons take priority over the number_input to avoid race conditions.
    if prev_hit:
        st.session_state.preview_page_num = max(1, cur - 1)
        st.rerun()
    elif next_hit:
        st.session_state.preview_page_num = min(total, cur + 1)
        st.rerun()
    elif int(jumped) != cur:
        st.session_state.preview_page_num = int(jumped)
        st.rerun()

    st.markdown(
        f"<div style='text-align:center;font-size:0.78rem;color:#8890b0;"
        f"margin-top:4px;margin-bottom:2px'>Page {cur} of {total}</div>",
        unsafe_allow_html=True,
    )

    # ── Render current page ────────────────────────────────────────
    st.markdown(
        "<div class='section-header'>Page preview</div>",
        unsafe_allow_html=True,
    )

    with st.spinner(f"Rendering page {cur} of {total}…"):
        b64 = render_single_page(pdf_bytes, cur)

    if b64:
        st.markdown(f"""
        <div style="display:flex;justify-content:center;margin:0.5rem 0 0.8rem">
          <div style="background:#1c2030;border:1px solid #2e3450;border-radius:10px;
                      padding:8px;box-shadow:0 4px 28px rgba(0,0,0,0.55);
                      max-width:720px;width:100%">
            <img src="data:image/png;base64,{b64}"
                 style="width:100%;display:block;border-radius:6px">
            <div style="text-align:center;font-size:0.65rem;color:#8890b0;
                        margin-top:6px;padding-bottom:2px">
              Page {cur} / {total}
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card">
          <span style="color:#e8edf8;font-weight:600">Renderer not available.</span><br>
          <span style="font-size:0.8rem;color:#b8c0d8">
            Install <code>pymupdf</code>: <code>pip install pymupdf</code>
          </span>
        </div>
        """, unsafe_allow_html=True)

    # ── Step navigation ────────────────────────────────────────────
    st.markdown(
        "<div class='section-header'>Navigation</div>",
        unsafe_allow_html=True,
    )
    _s1, back_col, next_col, _s2 = st.columns([1, 2, 2, 1])
    with back_col:
        if st.button("← Back to Upload", key="back_to1", use_container_width=True):
            st.session_state.step = 1
            st.rerun()
    with next_col:
        if st.button("Extract Text →", key="to_step3", use_container_width=True):
            st.session_state.step = 3
            st.rerun()