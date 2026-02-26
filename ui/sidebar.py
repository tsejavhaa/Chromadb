"""
ui/sidebar.py
─────────────
Sidebar navigation with a reliable Show/Hide toggle.
"""

import streamlit as st

STEPS = [
    (1, "Upload PDF"),
    (2, "Preview PDF"),
    (3, "Extract Text"),
    (4, "Configure"),
    (5, "Embed & Store"),
    (6, "Search"),
]


def sidebar_nav(defaults: dict, job_store: dict):

    with st.sidebar:
        st.markdown("""
        <div style="padding:1rem 0 1.2rem">
          <div style="font-family:'Syne',sans-serif;font-size:1.2rem;font-weight:800;
                      color:#f5a623;letter-spacing:-0.02em;">⬡ VecDock</div>
          <div style="font-size:0.65rem;color:#8890b0;text-transform:uppercase;
                      letter-spacing:0.1em;margin-top:2px;">PDF → Vector DB</div>
        </div>
        """, unsafe_allow_html=True)

        cur = st.session_state.step
        for num, label in STEPS:
            if num == cur:
                cls, dot = "active", "dot-active"
            elif num < cur:
                cls, dot = "done", "dot-done"
            else:
                cls, dot = "locked", "dot-locked"
            st.markdown(f"""
            <div class="sb-item {cls}">
              <div class="sb-dot {dot}"></div>
              <div class="sb-lbl">{num}. {label}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown(
            "<hr style='border-color:#2e3450;margin:1.2rem 0'>",
            unsafe_allow_html=True,
        )

        # ── DB status ─────────────────────────────────────────────
        col = st.session_state.get("collection")
        if col is not None:
            try:
                count = col.count()
                st.markdown(f"""
                <div class="card card-success" style="padding:0.8rem 1rem">
                  <div style="font-size:0.62rem;color:#8890b0;text-transform:uppercase;
                              letter-spacing:0.08em;">DB Status</div>
                  <div style="font-family:'Syne',sans-serif;font-size:1.1rem;
                              font-weight:700;color:#4ade80;">{count}</div>
                  <div style="font-size:0.68rem;color:#8890b0;">chunks stored</div>
                  <div style="font-size:0.68rem;color:#8890b0;margin-top:4px;">
                    📁 {st.session_state.collection_name}
                  </div>
                </div>
                """, unsafe_allow_html=True)
            except Exception:
                pass

        if st.session_state.get("pdf_name"):
            st.markdown(f"""
            <div class="card" style="padding:0.8rem 1rem;margin-top:0.5rem">
              <div style="font-size:0.62rem;color:#8890b0;text-transform:uppercase;
                          letter-spacing:0.08em;">Loaded File</div>
              <div style="font-size:0.75rem;color:#e8edf8;word-break:break-all;margin-top:4px;">
                📄 {st.session_state.pdf_name}
              </div>
            </div>
            """, unsafe_allow_html=True)

        # ── Start Over ────────────────────────────────────────────
        st.markdown("<div style='margin-top:1.5rem'>", unsafe_allow_html=True)
        if st.button("↺  Start Over", key="reset_btn"):
            job_id = st.session_state.get("embed_job_id")
            if job_id and job_id in job_store:
                job_store[job_id].cancel()
                job_store.pop(job_id, None)
            for k, v in defaults.items():
                st.session_state[k] = v
            st.session_state.pop("extracted_pages", None)
            st.session_state.pop("pdf_total_pages", None)
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)