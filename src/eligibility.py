"""Applies the rule-based Python and AI-project eligibility filter."""

from src.config import AI_AGENTIC_KEYWORDS, PYTHON_KEYWORDS
from src.models import CandidateExtraction, EligibilityResult


def check_eligibility(extraction: CandidateExtraction) -> EligibilityResult:
    """Return eligibility based on Python and AI-project evidence."""
    searchable_text = " ".join([*extraction.skills, *extraction.projects, extraction.python_evidence, extraction.ai_evidence]).casefold()
    has_python_evidence = any(keyword.casefold() in searchable_text for keyword in PYTHON_KEYWORDS)
    has_ai_evidence = any(keyword.casefold() in searchable_text for keyword in AI_AGENTIC_KEYWORDS)
    rejection_reasons = []
    if not has_python_evidence:
        rejection_reasons.append("No evidence of Python stack")
    if not has_ai_evidence:
        rejection_reasons.append("No AI/agentic project evidence")
    return EligibilityResult(eligible=not rejection_reasons, rejection_reasons=rejection_reasons, matched_skills=extraction.skills)
