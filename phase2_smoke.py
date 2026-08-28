"""Manual development verification script; not part of the production pipeline."""

import asyncio
from pathlib import Path

from src.extractor import extract_candidate
from src.parser import parse_resume


async def main() -> None:
    for resume_path in list(sorted(Path("resumes").glob("*.pdf")))[:5]:
        resume_text = parse_resume(resume_path)
        extraction = await extract_candidate(resume_text or "")
        print(f"\n=== {resume_path.name} ===")
        print(
            extraction.model_dump_json(
                indent=2,
                exclude_none=False,
                exclude_unset=False,
                exclude_defaults=False,
            )
            if extraction
            else "EXTRACTION FAILED"
        )


if __name__ == "__main__":
    asyncio.run(main())
