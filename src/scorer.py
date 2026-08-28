"""Builds final candidate score breakdowns from extracted and GitHub signals."""

import re
from src.config import ENGINEERING_DEPTH_KEYWORDS, WEIGHT_ENGINEERING_DEPTH
from src.models import CandidateExtraction, GithubEnrichment, ScoreBreakdown


def engineering_depth_score(extraction: CandidateExtraction) -> int:
    """Score deterministic engineering signals found in projects and skills."""
    searchable_text = " ".join([*extraction.projects, *extraction.skills]).casefold()
    distinct_matches = sum(re.search(rf"\b{re.escape(keyword.casefold())}\b", searchable_text) is not None for keyword in ENGINEERING_DEPTH_KEYWORDS)
    # Map breadth of deterministic engineering signals to the 0-5 rubric rather
    # than treating every matching keyword as a directly transferable point.
    if distinct_matches == 0:
        return 0
    if distinct_matches <= 2:
        return 1
    if distinct_matches <= 4:
        return 2
    if distinct_matches <= 6:
        return 3
    if distinct_matches <= 8:
        return 4
    return WEIGHT_ENGINEERING_DEPTH


def score_candidate(extraction: CandidateExtraction, github: GithubEnrichment) -> ScoreBreakdown:
    """Combine extraction, GitHub, and engineering-depth scores."""
    return ScoreBreakdown(ai_project_depth=extraction.ai_project_depth_score, python_backend=extraction.python_backend_score, cloud_fullstack=extraction.cloud_fullstack_score, github=github.score, engineering_depth=engineering_depth_score(extraction))
