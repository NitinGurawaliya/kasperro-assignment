"""Tests candidate score breakdown construction."""

from src.config import WEIGHT_GITHUB
from src.models import CandidateExtraction, GithubEnrichment
from src.scorer import score_candidate


def test_total_score_sums_breakdown_correctly():
    extraction = CandidateExtraction(ai_project_depth_score=31, python_backend_score=24, cloud_fullstack_score=12)
    github = GithubEnrichment(status="ok", score=7, summary="Active public profile.")
    breakdown = score_candidate(extraction, github)
    assert sum(breakdown.model_dump().values()) == 74


def test_github_score_never_exceeds_cap():
    extraction = CandidateExtraction()
    github = GithubEnrichment(status="ok", score=WEIGHT_GITHUB, summary="Maximum GitHub score.")
    breakdown = score_candidate(extraction, github)
    assert breakdown.github == WEIGHT_GITHUB
    assert breakdown.github <= WEIGHT_GITHUB


def test_missing_github_scores_zero_without_error():
    extraction = CandidateExtraction()
    github = GithubEnrichment(status="missing", score=0, summary="No GitHub profile listed.")
    breakdown = score_candidate(extraction, github)
    assert breakdown.github == 0
