"""
utils/pdf_utils.py
──────────────────
PDF operations: page count, single-page render, text extraction, OCR.
No Streamlit imports — pure data processing only.
"""

import io
import base64
from typing import Optional


# ── Page count (cheap — no rendering) ────────────────────────────

def get_pdf_page_count(pdf_bytes: bytes) -> int:
    """Return total page count without rendering any page."""
    try:
        import fitz
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        n = len(doc)
        doc.close()
        return n
    except ImportError:
        pass
    try:
        from pypdf import PdfReader
        return len(PdfReader(io.BytesIO(pdf_bytes)).pages)
    except Exception:
        pass
    return 0


# ── Single-page renderer ─────────────────────────────────────────

def _pil_to_b64(pil_img, fmt: str = "PNG") -> str:
    buf = io.BytesIO()
    pil_img.save(buf, format=fmt)
    return base64.b64encode(buf.getvalue()).decode()


def render_single_page(pdf_bytes: bytes, page_num: int) -> Optional[str]:
    """
    Render ONE page (1-based index) and return its base64 PNG string.
    Only processes one page at a time — safe for very large PDFs.
    Returns None if no renderer is available.
    """
    try:
        import fitz
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        page = doc[page_num - 1]
        mat = fitz.Matrix(1.6, 1.6)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        b64 = base64.b64encode(pix.tobytes("png")).decode()
        doc.close()
        return b64
    except ImportError:
        pass
    try:
        from pdf2image import convert_from_bytes
        images = convert_from_bytes(
            pdf_bytes, dpi=130,
            first_page=page_num,
            last_page=page_num,
        )
        if images:
            return _pil_to_b64(images[0])
    except Exception:
        pass
    return None


# ── Text extraction ──────────────────────────────────────────────

def extract_text(pdf_bytes: bytes, ocr_threshold: int = 50) -> list[dict]:
    """
    Extract text from every page.
    Returns list of dicts: {page_num, text, source}
    source is 'text' for native text layer, 'ocr' for OCR-derived.
    """
    results = []
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for i, page in enumerate(pdf.pages):
                text = (page.extract_text() or "").strip()
                source = "text"
                if len(text) < ocr_threshold:
                    ocr = _try_ocr_page(pdf_bytes, i + 1)
                    if ocr.strip():
                        text = ocr.strip()
                        source = "ocr"
                results.append({"page_num": i + 1, "text": text, "source": source})
        return results
    except ImportError:
        pass

    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(pdf_bytes))
        for i, page in enumerate(reader.pages):
            text = (page.extract_text() or "").strip()
            results.append({"page_num": i + 1, "text": text, "source": "text"})
        return results
    except ImportError:
        pass

    return []


def _try_ocr_page(pdf_bytes: bytes, page_num: int) -> str:
    """Run Tesseract OCR on a single page. Returns empty string on failure."""
    try:
        import pytesseract
        from pdf2image import convert_from_bytes
        images = convert_from_bytes(
            pdf_bytes,
            first_page=page_num,
            last_page=page_num,
            dpi=200,
        )
        if images:
            return pytesseract.image_to_string(images[0])
    except Exception:
        pass
    return ""