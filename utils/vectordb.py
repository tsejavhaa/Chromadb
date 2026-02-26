"""
utils/vectordb.py
─────────────────
Embedding model loading, ChromaDB collection management,
search, and the background embed worker with live status logging.
No Streamlit imports — pure processing only.
"""

import time
import concurrent.futures
from typing import Optional

from utils.chunker import Chunk, build_chunks

# ── Module-level executor & stores ───────────────────────────────
# Futures are not serialisable → can't go in st.session_state.
# We key by a session-unique job_id string instead.

_executor  = concurrent.futures.ThreadPoolExecutor(max_workers=1)
_job_store: dict[str, concurrent.futures.Future] = {}
_job_logs:  dict[str, list[str]] = {}   # job_id → list of status messages


def get_job_logs(job_id: str) -> list[str]:
    return list(_job_logs.get(job_id, []))


def cancel_job(job_id: str) -> None:
    fut = _job_store.pop(job_id, None)
    if fut:
        fut.cancel()
    _job_logs.pop(job_id, None)


# ── Embedding factories ───────────────────────────────────────────

def load_embedding_function(
    model_type: str,
    st_model: str,
    ollama_url: str,
    ollama_model: str,
    log_fn=None,
):
    """
    Load and return a ChromaDB-compatible embedding function.
    Calls log_fn(msg) with progress strings (safe to call from any thread).
    """
    def _log(msg):
        if log_fn:
            log_fn(msg)

    if model_type == "sentence-transformers":
        _log(f"📦  Importing sentence-transformers…")
        from chromadb.utils import embedding_functions
        _log(f"⬇️   Downloading / loading model '{st_model}' from HuggingFace Hub…")
        _log(f"     (first run downloads ~90 MB, subsequent runs load from cache)")
        ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=st_model)
        _log(f"✅  Model '{st_model}' ready.")
        return ef

    elif model_type == "ollama":
        _log(f"🦙  Connecting to Ollama at {ollama_url}…")
        _log(f"     Model: {ollama_model}  (make sure Ollama is running)")
        from chromadb.utils import embedding_functions
        ef = embedding_functions.OllamaEmbeddingFunction(
            url=ollama_url,
            model_name=ollama_model,
        )
        _log(f"✅  Ollama embedding function ready.")
        return ef

    raise ValueError(f"Unknown embedding model type: {model_type!r}")


# ── ChromaDB helpers ──────────────────────────────────────────────

def create_collection(name: str, db_path: str, ef, log_fn=None):
    def _log(msg):
        if log_fn:
            log_fn(msg)

    _log(f"💾  Opening ChromaDB at '{db_path}'…")
    import chromadb
    client = chromadb.PersistentClient(path=db_path)

    _log(f"🗑️   Clearing existing collection '{name}' (if any)…")
    try:
        client.delete_collection(name)
    except Exception:
        pass

    _log(f"🆕  Creating collection '{name}' with cosine similarity…")
    col = client.get_or_create_collection(
        name=name,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"},
    )
    _log(f"✅  Collection ready.")
    return col


def upsert_chunks(col, chunks: list[Chunk], batch_size: int = 64, log_fn=None) -> int:
    """Upsert all chunks in batches. Returns stored count."""
    def _log(msg):
        if log_fn:
            log_fn(msg)

    total = len(chunks)
    _log(f"🔢  Embedding and storing {total} chunks in batches of {batch_size}…")

    for i in range(0, total, batch_size):
        batch = chunks[i: i + batch_size]
        col.upsert(
            ids=[c.chunk_id for c in batch],
            documents=[c.text for c in batch],
            metadatas=[c.metadata for c in batch],
        )
        done = min(i + batch_size, total)
        pct  = int(done / total * 100)
        _log(f"     [{pct:3d}%]  {done}/{total} chunks stored")

    _log(f"✅  All {total} chunks embedded and stored.")
    return total


def do_search(
    col,
    query: str,
    search_type: str,
    top_k: int,
    filter_page: Optional[int] = None,
) -> list[dict]:
    kwargs: dict = {"query_texts": [query], "n_results": min(top_k, col.count())}
    if filter_page:
        kwargs["where"] = {"page": filter_page}
    if search_type == "keyword":
        kwargs["where_document"] = {"$contains": query}

    results = col.query(**kwargs)
    out = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        out.append({
            "text":     doc,
            "metadata": meta,
            "score":    round(1 - dist, 4),
            "distance": round(dist, 4),
        })
    return out


# ── Background embed worker ───────────────────────────────────────

def _embed_worker(
    job_id: str,
    pages: list[dict],
    method: str,
    chunk_size: int,
    chunk_overlap: int,
    pdf_name: str,
    model_type: str,
    st_model: str,
    ollama_url: str,
    ollama_model: str,
    collection_name: str,
    db_path: str,
) -> tuple:
    """
    Runs entirely on a ThreadPoolExecutor worker thread.
    Appends human-readable status lines to _job_logs[job_id].
    Returns (chunks, collection, stored_count).
    """
    _job_logs[job_id] = []

    def log(msg: str):
        _job_logs[job_id].append(msg)

    try:
        # 1. Chunk
        log("✂️   Building text chunks…")
        chunks = build_chunks(pages, method, chunk_size, chunk_overlap, pdf_name)
        log(f"✅  Created {len(chunks)} chunks  "
            f"(method={method}, size={chunk_size}, overlap={chunk_overlap})")

        # 2. Load embedding model
        log("")
        log("─── Loading embedding model ───────────────")
        ef = load_embedding_function(model_type, st_model, ollama_url, ollama_model, log_fn=log)

        # 3. Create ChromaDB collection
        log("")
        log("─── Setting up ChromaDB ───────────────────")
        col = create_collection(collection_name, db_path, ef, log_fn=log)

        # 4. Embed + store
        log("")
        log("─── Embedding chunks ──────────────────────")
        stored = upsert_chunks(col, chunks, log_fn=log)

        log("")
        log(f"🎉  Done! {stored} chunks stored in '{collection_name}'.")
        return chunks, col, stored

    except Exception as exc:
        log(f"❌  Error: {exc}")
        raise


def submit_embed_job(
    pages: list[dict],
    method: str,
    chunk_size: int,
    chunk_overlap: int,
    pdf_name: str,
    model_type: str,
    st_model: str,
    ollama_url: str,
    ollama_model: str,
    collection_name: str,
    db_path: str,
) -> str:
    """Submit the embed job to the background thread. Returns job_id."""
    import uuid
    job_id = str(uuid.uuid4())
    _job_logs[job_id] = ["⏳  Job queued…"]
    future = _executor.submit(
        _embed_worker,
        job_id, pages, method, chunk_size, chunk_overlap, pdf_name,
        model_type, st_model, ollama_url, ollama_model,
        collection_name, db_path,
    )
    _job_store[job_id] = future
    return job_id


def poll_job(job_id: str):
    """
    Check the state of a submitted job.
    Returns ('running', logs) | ('done', result) | ('error', exc_str)
    """
    future = _job_store.get(job_id)
    logs   = get_job_logs(job_id)

    if future is None:
        return "error", ["Job not found."]

    if not future.done():
        return "running", logs

    try:
        result = future.result()
        _job_store.pop(job_id, None)
        return "done", result
    except Exception as exc:
        _job_store.pop(job_id, None)
        return "error", logs + [f"❌ {exc}"]