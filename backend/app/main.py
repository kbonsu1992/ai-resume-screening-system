from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models.schemas import KeywordScreenResult, KeywordScreeningResponse, ScreeningResponse
from app.services.ai_screener import screen_candidates
from app.services.email_extractor import extract_email
from app.services.email_service import EmailNotConfiguredError, is_email_configured, send_rejection_email
from app.services.keyword_matcher import evaluate_keywords, parse_keywords
from app.services.resume_parser import extract_text

app = FastAPI(
    title="AI Resume Screening API",
    description="Screen resumes against job descriptions using AI or heuristic matching.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str | bool | None]:
    return {
        "status": "ok",
        "ai_enabled": bool(settings.openai_api_key),
        "model": settings.openai_model if settings.openai_api_key else None,
        "email_enabled": is_email_configured(),
    }


@app.post("/api/screen", response_model=ScreeningResponse)
async def screen_resumes(
    job_description: str = Form(..., min_length=20),
    job_title: str | None = Form(None),
    resumes: list[UploadFile] = File(...),
) -> ScreeningResponse:
    if not resumes:
        raise HTTPException(status_code=400, detail="Upload at least one resume.")
    if len(resumes) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 resumes per batch.")

    parsed: list[tuple[str, str]] = []
    for upload in resumes:
        content = await upload.read()
        if not content:
            raise HTTPException(status_code=400, detail=f"Empty file: {upload.filename}")
        try:
            text = extract_text(upload.filename or "resume.txt", content)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if len(text.strip()) < 50:
            raise HTTPException(
                status_code=400,
                detail=f"Could not extract enough text from {upload.filename}",
            )
        parsed.append((upload.filename or "resume", text))

    candidates, mode = screen_candidates(job_description, parsed, job_title)
    return ScreeningResponse(job_title=job_title, candidates=candidates, screening_mode=mode)


@app.post("/api/screen/keywords", response_model=KeywordScreeningResponse)
async def screen_by_keywords(
    keywords: str = Form(..., min_length=1),
    match_mode: str = Form("all"),
    job_title: str | None = Form(None),
    send_rejection_emails: bool = Form(True),
    resumes: list[UploadFile] = File(...),
) -> KeywordScreeningResponse:
    if match_mode not in ("all", "any"):
        raise HTTPException(status_code=400, detail="match_mode must be 'all' or 'any'.")

    keyword_list = parse_keywords(keywords)
    if not keyword_list:
        raise HTTPException(status_code=400, detail="Provide at least one keyword.")
    if not resumes:
        raise HTTPException(status_code=400, detail="Upload at least one resume.")
    if len(resumes) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 resumes per batch.")

    email_configured = is_email_configured()
    if send_rejection_emails and not email_configured:
        raise HTTPException(
            status_code=400,
            detail="Rejection emails requested but SMTP is not configured. "
            "Set SMTP_* variables in backend/.env or disable automatic emails.",
        )

    results: list[KeywordScreenResult] = []

    for upload in resumes:
        content = await upload.read()
        filename = upload.filename or "resume"
        if not content:
            raise HTTPException(status_code=400, detail=f"Empty file: {filename}")

        try:
            text = extract_text(filename, content)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        if len(text.strip()) < 20:
            raise HTTPException(
                status_code=400,
                detail=f"Could not extract enough text from {filename}",
            )

        passed, matched, missing = evaluate_keywords(text, keyword_list, match_mode)
        applicant_email = extract_email(text)
        status = "accepted" if passed else "rejected"

        email_sent = False
        email_error: str | None = None

        if status == "rejected" and send_rejection_emails:
            if not applicant_email:
                email_error = "No email found on resume."
            else:
                try:
                    send_rejection_email(applicant_email, job_title, missing)
                    email_sent = True
                except EmailNotConfiguredError as exc:
                    email_error = str(exc)
                except Exception as exc:
                    email_error = f"Failed to send: {exc}"

        results.append(
            KeywordScreenResult(
                filename=filename,
                status=status,
                applicant_email=applicant_email,
                matched_keywords=matched,
                missing_keywords=missing if status == "rejected" else [],
                rejection_email_sent=email_sent,
                rejection_email_error=email_error,
            )
        )

    accepted = sum(1 for r in results if r.status == "accepted")
    rejected = len(results) - accepted
    results.sort(key=lambda r: (r.status != "accepted", r.filename))

    return KeywordScreeningResponse(
        job_title=job_title,
        keywords=keyword_list,
        match_mode=match_mode,
        accepted_count=accepted,
        rejected_count=rejected,
        results=results,
        email_enabled=email_configured,
    )
