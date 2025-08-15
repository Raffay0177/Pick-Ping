from typing import List, Tuple

def parse_required_skills(raw: str) -> List[str]:
    if not raw:
        return []
    toks = [t.strip().lower() for t in raw.split(",") if t.strip()]
    seen = set()
    out = []
    for t in toks:
        if t not in seen:
            out.append(t)
            seen.add(t)
    return out

def percent_requirements_met(resume_text: str, required: List[str]) -> Tuple[float, List[str]]:
    if not required:
        return 0.0, []
    text = (resume_text or "").lower()
    hits = sum(1 for r in required if r in text)
    missing = [r for r in required if r not in text]
    percent = (hits / len(required)) * 100.0
    return percent, missing
