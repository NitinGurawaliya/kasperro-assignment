"""Provides the command-line interface for screening and ranking resume PDFs."""

import argparse
import asyncio
from pathlib import Path
from src.models import BatchSummary, ScreeningOutput
from src.pipeline import run_batch


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI resume screening & ranking")
    parser.add_argument("--input", type=str, default="./resumes", help="Directory of resume PDFs")
    parser.add_argument("--output", type=str, default="./output/results.json", help="Output JSON path")
    return parser.parse_args()


async def main() -> None:
    args = parse_args()
    input_dir = Path(args.input)
    output_path = Path(args.output)
    resume_paths = sorted(input_dir.glob("*.pdf"))
    results = await run_batch(resume_paths)
    eligible = sorted((result for result in results if result.eligible), 
                      key=lambda result: result.total_score if result.total_score is not None else -1, 
                      reverse=True
                    )
    for rank, result in enumerate(eligible, start=1):
        result.rank = rank
    rejected = [result for result in results if not result.eligible]
    summary = BatchSummary(total_resumes=len(results), parsed_ok=sum(result.parse_status != "parse_failed" for result in results), eligible=len(eligible), rejected=sum(not result.eligible and result.parse_status == "ok" for result in results), failed=sum(result.parse_status != "ok" for result in results))
    output = ScreeningOutput(summary=summary, candidates=[*eligible, *rejected])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output.model_dump_json(indent=2), encoding="utf-8")
    print("Batch summary: " f"total={summary.total_resumes} parsed={summary.parsed_ok} " f"eligible={summary.eligible} rejected={summary.rejected} failed={summary.failed}")


if __name__ == "__main__":
    asyncio.run(main())
