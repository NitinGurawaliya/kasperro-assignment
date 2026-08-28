"""Defines Pydantic models used throughout the resume-screening pipeline."""

from typing import Literal, Optional
from pydantic import BaseModel, Field


class CandidateExtraction(BaseModel):
    """Structured output of the extraction and preliminary-scoring LLM call."""
    name: Optional[str] = None
    email: Optional[str] = None
    github_url: Optional[str] = None
    skills: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)  # short descriptions, not just names
    # Evidence strings used by eligibility.py (rule-based check happens in code,
    # not here — this is just the evidence the LLM pulled out)
    python_evidence: str = ""
    ai_evidence: str = ""
    # LLM-assessed rubric sub-scores (see BUILD_SPEC.md section 7)
    ai_project_depth_score: int = Field(ge=0, le=40, default=0)
    ai_project_depth_reason: str = ""
    python_backend_score: int = Field(ge=0, le=30, default=0)
    python_backend_reason: str = ""
    cloud_fullstack_score: int = Field(ge=0, le=15, default=0)
    cloud_fullstack_reason: str = ""


class EligibilityResult(BaseModel):
    """Output of the rule-based hard filter."""
    eligible: bool
    rejection_reasons: list[str] = Field(default_factory=list)
    matched_skills: list[str] = Field(default_factory=list)


class GithubEnrichment(BaseModel):
    """Output of GitHub profile enrichment."""
    status: Literal["ok", "missing", "private_or_not_found", "rate_limited", "error"]
    score: int = Field(ge=0, le=10, default=0)
    summary: str = ""


class ScoreBreakdown(BaseModel):
    ai_project_depth: int = 0
    python_backend: int = 0
    cloud_fullstack: int = 0
    github: int = 0
    engineering_depth: int = 0


class CandidateResult(BaseModel):
    """Final per-candidate record written to results.json."""
    rank: Optional[int] = None
    candidate_name: Optional[str] = None
    eligible: bool
    rejection_reasons: list[str] = Field(default_factory=list)
    total_score: Optional[int] = None
    score_breakdown: ScoreBreakdown = Field(default_factory=ScoreBreakdown)
    matched_skills: list[str] = Field(default_factory=list)
    project_summary: Optional[str] = None
    github_summary: Optional[str] = None
    strengths: list[str] = Field(default_factory=list)
    concerns: list[str] = Field(default_factory=list)
    parse_status: Literal["ok", "parse_failed", "extraction_failed"] = "ok"
    source_file: Optional[str] = None


class BatchSummary(BaseModel):
    total_resumes: int
    parsed_ok: int
    eligible: int
    rejected: int
    failed: int


class ScreeningOutput(BaseModel):
    """Top-level shape written to output/results.json."""
    summary: BatchSummary
    candidates: list[CandidateResult] = Field(default_factory=list)
