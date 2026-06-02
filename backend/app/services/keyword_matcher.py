import re


def parse_keywords(raw: str) -> list[str]:
    parts = re.split(r"[,;\n]+", raw)
    return [p.strip() for p in parts if p.strip()]


def evaluate_keywords(
    resume_text: str,
    keywords: list[str],
    match_mode: str = "all",
) -> tuple[bool, list[str], list[str]]:
    """Return (passed, matched, missing)."""
    if not keywords:
        raise ValueError("At least one keyword is required.")

    lower_resume = resume_text.lower()
    matched: list[str] = []
    missing: list[str] = []

    for keyword in keywords:
        if _keyword_found(lower_resume, keyword):
            matched.append(keyword)
        else:
            missing.append(keyword)

    if match_mode == "any":
        passed = len(matched) > 0
    else:
        passed = len(missing) == 0

    return passed, matched, missing


def _keyword_found(resume_lower: str, keyword: str) -> bool:
    term = keyword.lower().strip()
    if not term:
        return False
    if " " in term:
        return term in resume_lower
    return re.search(rf"\b{re.escape(term)}\b", resume_lower) is not None
