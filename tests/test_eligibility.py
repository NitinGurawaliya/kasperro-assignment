"""Tests the rule-based candidate eligibility filter."""

from src.eligibility import check_eligibility
from src.models import CandidateExtraction


def test_python_only_no_ai_is_ineligible():
    extraction = CandidateExtraction(skills=["Python", "FastAPI"])
    result = check_eligibility(extraction)
    assert result.eligible is False
    assert result.rejection_reasons == ["No AI/agentic project evidence"]
    assert result.matched_skills == ["Python", "FastAPI"]


def test_ai_only_no_python_is_ineligible():
    extraction = CandidateExtraction(projects=["Built a RAG assistant with vector search."])
    result = check_eligibility(extraction)
    assert result.eligible is False
    assert result.rejection_reasons == ["No evidence of Python stack"]


def test_python_and_ai_present_is_eligible():
    extraction = CandidateExtraction(skills=["Python"], projects=["Created a LangChain retrieval assistant with embeddings."])
    result = check_eligibility(extraction)
    assert result.eligible is True
    assert result.rejection_reasons == []


def test_js_react_alongside_python_and_ai_still_eligible():
    extraction = CandidateExtraction(skills=["JavaScript", "React", "Python"], ai_evidence="Implemented a multi-agent customer support workflow.")
    result = check_eligibility(extraction)
    assert result.eligible is True
    assert result.rejection_reasons == []
    assert result.matched_skills == ["JavaScript", "React", "Python"]
