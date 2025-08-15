from __future__ import annotations
import os, tempfile, shutil
from typing import List
from fastapi import FastAPI, UploadFile, Form, Request, File
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from dotenv import load_dotenv

from .extract import extract_text_auto, extract_email_and_name
from .matching import parse_required_skills, percent_requirements_met
from .schemas import ProcessResponse, ProcessResult
from . import emailer, scheduler

load_dotenv()

app = FastAPI(title="HR Screening (70% Match)")
TEMPLATES = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return TEMPLATES.TemplateResponse("index.html", {"request": request})

@app.post("/process", response_model=ProcessResponse)
async def process(
    request: Request,
    needed_count: int = Form(..., ge=1),
    job_title: str = Form(...),
    required_skills: str = Form(...),
    send_emails: bool = Form(False),
    files: List[UploadFile] = File(...),
):
    strict_skills = parse_required_skills(required_skills)
    tempdir = tempfile.mkdtemp(prefix="hr_resumes_")
    results: List[ProcessResult] = []

    try:
        for f in files:
            dst = os.path.join(tempdir, f.filename)
            with open(dst, "wb") as out:
                shutil.copyfileobj(f.file, out)

            text = extract_text_auto(dst)
            email, name = extract_email_and_name(dst, text)

            pct, missing = percent_requirements_met(text, strict_skills)
            meets = pct >= 70.0

            notes = [f"Match: {pct:.1f}%"]
            if not email:
                notes.append("Email not found")
            if not name:
                notes.append("Name guessed from filename or email")
            if not text or len(text) < 50:
                notes.append("Low text content (OCR or wrong format?)")

            results.append(ProcessResult(
                name=name or "(Unknown Name)",
                email=email,
                meets_requirements=meets,
                missing_requirements=missing,
                notes="; ".join(notes),
                percent_match=round(pct, 1),
                meets_threshold=meets
            ))

        eligible = [r for r in results if r.meets_requirements and r.email]
        will_email = eligible[:needed_count]

        if send_emails:
            for r in will_email:
                try:
                    slot = scheduler.next_weekday_slot()
                    emailer.send_invite(r.email, r.name, job_title, slot)
                except Exception as e:
                    r.notes += f"; Email send failed: {e}"

        return ProcessResponse(
            needed_count=needed_count,
            total_uploaded=len(results),
            total_meeting_requirements=len(eligible),
            will_email_count=len(will_email),
            strict_required_skills=strict_skills,
            results=results
        )

    except ValidationError as ve:
        return HTMLResponse(str(ve), status_code=400)
    finally:
        shutil.rmtree(tempdir, ignore_errors=True)

