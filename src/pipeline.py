"""Runs the per-resume screening workflow and its bounded-concurrency batch."""

import asyncio
from pathlib import Path
from src.config import MAX_CONCURRENT_TASKS
from src.eligibility import check_eligibility
from src.extractor import extract_candidate
from src.github_enricher import enrich_github
from src.models import CandidateResult, GithubEnrichment
from src.parser import parse_resume
from src.scorer import score_candidate


async def process_one(resume_path: Path) -> CandidateResult:
    """Screen one resume and return a result even when an internal step fails."""
    source_file = str(resume_path)
    try:
        resume_text = parse_resume(resume_path)
        if resume_text is None:
            return CandidateResult(eligible=False, parse_status="parse_failed", source_file=source_file, concerns=["Resume could not be parsed."])
        extraction = await extract_candidate(resume_text)
        if extraction is None:
            return CandidateResult(eligible=False, parse_status="extraction_failed", source_file=source_file, concerns=["Resume extraction failed."])
        eligibility = check_eligibility(extraction)
        project_summary = "\n".join(extraction.projects) or None
        if not eligibility.eligible:
            return CandidateResult(candidate_name=extraction.name, eligible=False, rejection_reasons=eligibility.rejection_reasons, matched_skills=eligibility.matched_skills, project_summary=project_summary, parse_status="ok", source_file=source_file)
        github = await enrich_github(extraction.github_url) if extraction.github_url else GithubEnrichment(status="missing", score=0, summary="No GitHub profile listed.")
        breakdown = score_candidate(extraction, github)
        total_score = sum(breakdown.model_dump().values())
        return CandidateResult(candidate_name=extraction.name, eligible=True, total_score=total_score, score_breakdown=breakdown, matched_skills=eligibility.matched_skills, project_summary=project_summary, github_summary=github.summary, strengths=[reason for reason in (extraction.ai_project_depth_reason, extraction.python_backend_reason, extraction.cloud_fullstack_reason) if reason], parse_status="ok", source_file=source_file)
    except Exception:
        return CandidateResult(eligible=False, parse_status="extraction_failed", source_file=source_file, concerns=["Unexpected processing failure."])


async def run_batch(resume_paths: list[Path]) -> list[CandidateResult]:
    """Run screening across resume paths with bounded concurrency."""
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_TASKS)
    async def bounded_process(resume_path: Path) -> CandidateResult:
        async with semaphore:
            return await process_one(resume_path)
    results = await asyncio.gather(*(bounded_process(path) for path in resume_paths), return_exceptions=True)
    return [result if isinstance(result, CandidateResult) else CandidateResult(eligible=False, parse_status="extraction_failed", source_file=str(resume_paths[index]), concerns=["Unexpected batch processing failure."]) for index, result in enumerate(results)]
