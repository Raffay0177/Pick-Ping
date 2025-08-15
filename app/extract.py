import io
import os
import re
import unicodedata
from typing import Optional, Tuple

import fitz  # PyMuPDF
from docx import Document
from PIL import Image
import pytesseract


def _normalize_text(t: str) -> str:
    if not t:
        return ""
    t = unicodedata.normalize("NFKC", t)
    t = t.replace("\x00", " ")
    return " ".join(t.split())


EMAIL_REGEX = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)


def _pdf_text(path: str) -> str:
    parts = []
    with fitz.open(path) as doc:
        for page in doc:
            txt = page.get_text().strip()
            if txt:
                parts.append(txt)
    return _normalize_text("\n".join(parts))


def _pdf_ocr_if_needed(path: str, existing_text: str) -> str:
    if existing_text and len(existing_text) > 200:
        return existing_text
    out = [existing_text] if existing_text else []
    with fitz.open(path) as doc:
        for page in doc:
            pix = page.get_pixmap(dpi=200)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            out.append(pytesseract.image_to_string(img))
    return _normalize_text("\n".join(out))


def _docx_text(path: str) -> str:
    doc = Document(path)
    parts = [p.text for p in doc.paragraphs if p.text]
    return _normalize_text("\n".join(parts))


def _image_text(path: str) -> str:
    img = Image.open(path)
    return _normalize_text(pytesseract.image_to_string(img))


def extract_text_auto(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        raw = _pdf_text(path)
        return _pdf_ocr_if_needed(path, raw)
    if ext == ".docx":
        return _docx_text(path)
    if ext in [".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"]:
        return _image_text(path)
    # last resort: try OCR
    try:
        return _image_text(path)
    except Exception:
        return ""


def _guess_name_from_filename(filename: str) -> Optional[str]:
    base = filename.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    base = re.sub(r"\.[A-Za-z0-9]+$", "", base)
    base = re.sub(r"(?i)\b(cv|resume|resum|profile)\b", "", base)
    parts = re.split(r"[_\-\s\.]+", base)
    parts = [p for p in parts if p.strip()]
    tokens = [p for p in parts if p.isalpha() and len(p) >= 2][:3]
    if not tokens:
        return None
    return " ".join(w.capitalize() for w in tokens)


def _name_from_email_localpart(email: str) -> Optional[str]:
    if not email:
        return None
    local = email.split("@", 1)[0]
    local = re.sub(r"\d+", "", local)
    tokens = [t for t in re.split(r"[._\-]+", local) if t]
    if not tokens:
        return None
    return " ".join(w.capitalize() for w in tokens[:3])


def extract_email_and_name(path: str, text: str) -> Tuple[Optional[str], Optional[str]]:
    email = None
    if text:
        m = EMAIL_REGEX.search(text)
        if m:
            email = m.group(0)

    name = _guess_name_from_filename(path)

    if not name and text:
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        top = " ".join(lines[:5])
        m = re.search(r"\b([A-Z][a-z]{2,}\s+[A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,})?)\b", top)
        if m:
            name = m.group(1)

    if not name and email:
        name = _name_from_email_localpart(email)

    return email, name
