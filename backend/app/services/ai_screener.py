import json
import re
from typing import Any

from openai import OpenAI

from app.config import settings
from app.models.schemas import CandidateResult

COMMON_SKILLS = {
    "python", "javascript", "typescript", "java", "react", "node", "sql",
    "aws", "azure", "docker", "kubernetes", "machine learning", "data analysis",
    "project management", "agile", "scrum", "communication", "leadership",
    "excel", "power bi", "tableau", "fastapi", "django", "flask", "git",
    "ci/cd", "rest", "graphql", "mongodb", "postgresql", "redis",
}


def screen_candidates(
    job_description: str,
    resumes: list[tuple[str, str]],
    job_title: str | None = None,
) -> tuple[list[CandidateResult], str]:
    if settings.openai_api_key:
        return _screen_with_openai(job_description, resumes, job_title), "ai"
    return _screen_with_heuristics(job_description, resumes), "heuristic"


def _screen_with_openai(
    job_description: str,
    resumes: list[tuple[str, str]],
    job_title: str | None,
) -> list[CandidateResult]:
    client = OpenAI(api_key=settings.openai_api_key)
    results: list[CandidateResult] = []

    for filename, resume_text in resumes:
        trimmed = resume_text[: settings.max_resume_chars]
        prompt = f"""You are an expert technical recruiter. Score this candidate against the job description.

Job title: {job_title or "Not specified"}

Job description:
{job_description[:8000]}

Resume ({filename}):
{trimmed}

Respond with valid JSON only:
{{
  "score": <0-100 integer>,
  "recommendation": "<Strong Fit | Good Fit | Moderate Fit | Weak Fit | Not Recommended>",
  "strengths": ["...", "..."],
  "gaps": ["...", "..."],
  "summary": "<2-3 sentence explanation>"
}}"""

        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "You evaluate resumes fairly and return only JSON."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        data = json.loads(response.choices[0].message.content or "{}")
        results.append(_to_candidate_result(filename, data))

    return sorted(results, key=lambda c: c.score, reverse=True)


def _screen_with_heuristics(
    job_description: str,
    resumes: list[tuple[str, str]],
) -> list[CandidateResult]:
    job_skills = _extract_skills(job_description)
    job_words = set(re.findall(r"[a-z]{3,}", job_description.lower()))
    results: list[CandidateResult] = []

    for filename, resume_text in resumes:
        resume_lower = resume_text.lower()
        resume_skills = _extract_skills(resume_text)

        if job_skills:
            matched = job_skills & resume_skills
            skill_score = len(matched) / len(job_skills) * 70
            gaps = sorted(job_skills - resume_skills)[:5]
            strengths = sorted(matched)[:5]
        else:
            matched = job_words & set(re.findall(r"[a-z]{3,}", resume_lower))
            skill_score = min(len(matched) / max(len(job_words), 1) * 70, 70)
            gaps = []
            strengths = list(matched)[:5]

        years = _estimate_experience_years(resume_text)
        exp_bonus = min(years * 3, 20) if years else 0
        length_bonus = min(len(resume_text) / 2000, 10)
        score = min(round(skill_score + exp_bonus + length_bonus), 100)

        recommendation = _score_to_recommendation(score)
        summary = (
            f"Heuristic match: {len(matched)} aligned skills/terms. "
            f"Estimated experience: {years or 'unknown'} years."
        )
        if not settings.openai_api_key:
            summary += " Add OPENAI_API_KEY for AI-powered screening."

        results.append(
            CandidateResult(
                filename=filename,
                score=float(score),
                recommendation=recommendation,
                strengths=strengths or ["Relevant keywords found in resume"],
                gaps=gaps or ["Unable to infer specific gaps without AI"],
                summary=summary,
            )
        )

    return sorted(results, key=lambda c: c.score, reverse=True)


def _extract_skills(text: str) -> set[str]:
    lower = text.lower()
    found = {skill for skill in COMMON_SKILLS if skill in lower}
    for token in re.findall(r"\b[a-z][a-z0-9+#./-]{1,24}\b", lower):
        if len(token) > 2 and token in COMMON_SKILLS:
            found.add(token)
    return found


def _estimate_experience_years(text: str) -> int | None:
    patterns = [
        r"(\d+)\+?\s*years?\s+(?:of\s+)?experience",
        r"experience[:\s]+(\d+)\+?\s*years?",
    ]
    years: list[int] = []
    for pattern in patterns:
        years.extend(int(m) for m in re.findall(pattern, text.lower()))
    return max(years) if years else None


def _score_to_recommendation(score: float) -> str:
    if score >= 85:
        return "Strong Fit"
    if score >= 70:
        return "Good Fit"
    if score >= 55:
        return "Moderate Fit"
    if score >= 40:
        return "Weak Fit"
    return "Not Recommended"


def _to_candidate_result(filename: str, data: dict[str, Any]) -> CandidateResult:
    return CandidateResult(
        filename=filename,
        score=float(min(max(data.get("score", 0), 0), 100)),
        recommendation=str(data.get("recommendation", "Moderate Fit")),
        strengths=list(data.get("strengths", []))[:6],
        gaps=list(data.get("gaps", []))[:6],
        summary=str(data.get("summary", "No summary provided.")),
    )
