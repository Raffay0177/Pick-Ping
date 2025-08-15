
import re
import unicodedata

EMAIL_REGEX = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)

def normalize_text(t: str) -> str:
    if not t:
        return ""
    t = unicodedata.normalize("NFKC", t)
    return " ".join(t.replace("\x00", " ").split())

def extract_email_anywhere(text: str) -> str | None:
    if not text:
        return None
    m = EMAIL_REGEX.search(text)
    return m.group(0) if m else None

def guess_name_from_filename(filename: str) -> str | None:
    """
    Examples:
      'ali_khan_resume.pdf' -> 'Ali Khan'
      'CV-Fatima-Zahid.docx' -> 'Fatima Zahid'
    """
    base = filename.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    base = re.sub(r"\.[A-Za-z0-9]+$", "", base)           # remove extension
    base = re.sub(r"(?i)\b(cv|resume|resum|profile)\b", "", base)
    parts = re.split(r"[_\-\s\.]+", base)
    parts = [p for p in parts if p.strip()]
    if not parts:
        return None
    # take first 2–3 tokens that look like names
    tokens = [p for p in parts if p.isalpha() and len(p) >= 2][:3]
    if not tokens:
        return None
    return " ".join(w.capitalize() for w in tokens)

def name_from_email_localpart(email: str) -> str | None:
    """
    'ali.khan23@gmail.com' -> 'Ali Khan'
    """
    if not email:
        return None
    local = email.split("@", 1)[0]
    local = re.sub(r"\d+", "", local)  # remove digits
    tokens = re.split(r"[._\-]+", local)
    tokens = [t for t in tokens if t]
    if not tokens:
        return None
    return " ".join(w.capitalize() for w in tokens[:3])
