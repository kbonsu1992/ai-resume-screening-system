from pydantic import BaseModel, Field


class ScreeningCriterion(BaseModel):
    name: str
    weight: float = Field(ge=0, le=1, default=1.0)


class CandidateResult(BaseModel):
    filename: str
    score: float = Field(ge=0, le=100)
    recommendation: str
    strengths: list[str]
    gaps: list[str]
    summary: str


class ScreeningResponse(BaseModel):
    job_title: str | None = None
    candidates: list[CandidateResult]
    screening_mode: str


class KeywordScreenResult(BaseModel):
    filename: str
    status: str  # "accepted" | "rejected"
    applicant_email: str | None = None
    matched_keywords: list[str]
    missing_keywords: list[str]
    rejection_email_sent: bool = False
    rejection_email_error: str | None = None


class KeywordScreeningResponse(BaseModel):
    job_title: str | None = None
    keywords: list[str]
    match_mode: str
    accepted_count: int
    rejected_count: int
    results: list[KeywordScreenResult]
    email_enabled: bool
