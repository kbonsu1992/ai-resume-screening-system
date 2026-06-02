import re

EMAIL_RE = re.compile(
    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    re.IGNORECASE,
)

IGNORED_LOCAL_PARTS = {"noreply", "no-reply", "hr", "careers", "jobs", "recruiting", "info"}
IGNORED_DOMAINS = {"example.com", "email.com", "domain.com", "test.com", "sample.com"}


def extract_email(resume_text: str) -> str | None:
    candidates: list[str] = []
    for match in EMAIL_RE.finditer(resume_text):
        email = match.group(0).lower()
        if _is_plausible_applicant_email(email):
            candidates.append(email)

    if not candidates:
        return None

    # Prefer emails on lines that mention "email" or appear in the header (first 800 chars)
    header = resume_text[:800].lower()
    for email in candidates:
        if email in header.lower():
            return email

    return candidates[0]


def _is_plausible_applicant_email(email: str) -> bool:
    local, _, domain = email.partition("@")
    if domain in IGNORED_DOMAINS:
        return False
    if local.split("+")[0] in IGNORED_LOCAL_PARTS:
        return False
    if len(local) < 2:
        return False
    return True
