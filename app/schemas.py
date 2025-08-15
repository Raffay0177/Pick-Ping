

from pydantic import BaseModel
from typing import List, Optional

class ProcessResult(BaseModel):
    name: str
    email: Optional[str] = None
    meets_requirements: bool        # ✅ matches what main.py sends
    missing_requirements: List[str]
    notes: str
    percent_match: float            # ✅ required field
    meets_threshold: bool           # ✅ required field

class ProcessResponse(BaseModel):
    needed_count: int
    total_uploaded: int
    total_meeting_requirements: int
    will_email_count: int
    strict_required_skills: List[str]
    results: List[ProcessResult]

