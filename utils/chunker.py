"""
utils/chunker.py
────────────────
Text chunking: three strategies (sentence, paragraph, fixed-window).
No Streamlit imports — pure data processing only.
"""

import re
import uuid
from dataclasses import dataclass, field


@dataclass
class Chunk:
    chunk_id:    str
    text:        str
    page_num:    int
    chunk_index: int
    source:      str        # 'text' | 'ocr'
    char_count:  int
    metadata:    dict = field(default_factory=dict)


# ── Strategy implementations ─────────────────────────────────────

def _split_sentences(text: str) -> list[str]:
    parts = re.split(r'(?<=[.!?])\s+|\n{2,}', text)
    return [p.strip() for p in parts if p.strip()]


def _fixed_chunks(text: str, size: int, overlap: int) -> list[str]:
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end])
        if size - overlap <= 0:
            break
        start += size - overlap
    return chunks


def _paragraph_chunks(text: str, size: int, overlap: int) -> list[str]:
    paras = [p.strip() for p in re.split(r'\n{2,}', text) if p.strip()]
    chunks, cur = [], ""
    for para in paras:
        if len(cur) + len(para) > size and cur:
            chunks.append(cur.strip())
            cur = cur[-overlap:] + " " + para if overlap else para
        else:
            cur = (cur + "\n\n" + para).strip() if cur else para
    if cur:
        chunks.append(cur.strip())
    return chunks


def _sentence_chunks(text: str, size: int, overlap: int) -> list[str]:
    sentences = _split_sentences(text)
    chunks, raw, cur_len = [], [], 0
    for sent in sentences:
        if cur_len + len(sent) > size and raw:
            chunk_text = " ".join(raw)
            chunks.append(chunk_text)
            tail = chunk_text[-overlap:] if overlap else ""
            raw = [tail] if tail else []
            cur_len = len(tail)
        raw.append(sent)
        cur_len += len(sent) + 1
    if raw:
        ct = " ".join(raw).strip()
        if ct:
            chunks.append(ct)
    return chunks


# ── Public API ────────────────────────────────────────────────────

def build_chunks(
    pages: list[dict],
    method: str,
    chunk_size: int,
    chunk_overlap: int,
    pdf_name: str,
) -> list[Chunk]:
    """
    Split extracted pages into chunks using the chosen strategy.

    Args:
        pages:         list of {page_num, text, source} dicts
        method:        'sentence' | 'paragraph' | 'fixed'
        chunk_size:    target max characters per chunk
        chunk_overlap: characters of overlap between consecutive chunks
        pdf_name:      source filename stored in metadata

    Returns:
        list of Chunk objects ready for embedding
    """
    _strategies = {
        "sentence":  _sentence_chunks,
        "paragraph": _paragraph_chunks,
        "fixed":     _fixed_chunks,
    }
    split_fn = _strategies.get(method, _sentence_chunks)

    chunks: list[Chunk] = []
    for page in pages:
        text = page.get("text", "")
        if not text.strip():
            continue
        raw_chunks = split_fn(text, chunk_size, chunk_overlap)
        for idx, ct in enumerate(raw_chunks):
            if not ct.strip():
                continue
            chunks.append(Chunk(
                chunk_id=str(uuid.uuid4()),
                text=ct,
                page_num=page["page_num"],
                chunk_index=idx,
                source=page["source"],
                char_count=len(ct),
                metadata={
                    "pdf_name":    pdf_name,
                    "page":        page["page_num"],
                    "chunk_index": idx,
                    "source":      page["source"],
                },
            ))
    return chunks