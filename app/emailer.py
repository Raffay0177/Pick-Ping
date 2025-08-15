import os
import smtplib
from email.mime.text import MIMEText
from email.utils import formataddr
from dotenv import load_dotenv

def send_invite(to_email: str, to_name: str | None, job_title: str, slot_iso: str | None) -> None:
    """
    Sends an interview invitation email using Gmail SMTP.
    Reads credentials fresh from .env every time.
    """

    # Load environment variables from .env
    load_dotenv()

    HR = os.getenv("HR_GMAIL_USER")
    PW = os.getenv("HR_GMAIL_APP_PASSWORD")

    # Remove accidental spaces in password
    if PW:
        PW = PW.replace(" ", "")

    # Safety checks
    if not HR or not PW:
        raise RuntimeError("Email not configured: set HR_GMAIL_USER and HR_GMAIL_APP_PASSWORD in .env")
    if not to_email:
        raise ValueError("Missing recipient email.")

    # Email subject & body
    subj = f"Interview Invitation — {job_title}"
    greet_name = to_name or "Candidate"
    slot_line = f"\nInterview slot: {slot_iso}\n" if slot_iso else "\nWe will follow up shortly to schedule your interview.\n"

    body = f"""Hello {greet_name},

You meet the core requirements for our {job_title} role.{slot_line}
Please reply if the time doesn't work for you.

Best regards,
HR Team
"""

    # Build email
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subj
    msg["From"] = formataddr(("HR Team", HR))
    msg["To"] = to_email

    # Send via Gmail SMTP
    with smtplib.SMTP("smtp.gmail.com", 587) as s:
        s.starttls()
        s.login(HR, PW)
        s.send_message(msg)

# Debug mode — run directly to test credentials
if __name__ == "__main__":
    load_dotenv()
    HR = os.getenv("HR_GMAIL_USER")
    PW = os.getenv("HR_GMAIL_APP_PASSWORD")
    print("HR_GMAIL_USER:", HR)
    print("HR_GMAIL_APP_PASSWORD set:", bool(PW))

