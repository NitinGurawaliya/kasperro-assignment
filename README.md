# AI Resume Screening & Ranking System

This CLI parses PDF resumes, extracts structured candidate evidence, applies a hard eligibility filter, scores eligible candidates, optionally enriches public GitHub activity, and writes ranked JSON output. `BUILD_SPEC.md` remains the source of truth for the assignment architecture.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in OPENAI_API_KEY, optionally GITHUB_TOKEN
```

## Run

```bash
python main.py --input ./resumes --output ./output/results.json
```

## Run tests

```bash
pytest
```

For a manual development check of structured LLM extraction on a few supplied resumes, run `python phase2_smoke.py`. It is not part of the production pipeline.

## Design Decisions

- Eligibility is a rule-based hard filter, separate from LLM scoring. This keeps the Python and AI/agentic evidence gate deterministic, reviewable, and immune to an LLM's score calibration. Labels such as "AI Engineer" or "Cloud Engineer" without actual Python implementation evidence do not pass the filter.
- Extraction and the three rubric sub-scores are combined into one structured LLM call per resume. This avoids a second model round-trip and fits the assignment's time box while preserving evidence and score reasons together.
- AI/agentic eligibility is deliberately scoped to LLM/agentic-era work such as LangChain, RAG, embeddings, vector search, tool-calling, and agents. Classical ML or computer-vision work alone, such as a CNN classifier, is correctly outside that scope under the assignment's framing.
- Engineering depth is a deterministic keyword scan over extracted projects and skills. It uses word-boundary regex matching rather than substring matching, so signals remain fast and auditable without accidental overlaps such as `test` in `pytest`.
- GitHub enrichment is optional, capped at 10 points, cached within a run, and never affects eligibility or blocks a candidate when an API lookup fails.

## If I Had More Time

- Add DOCX resume parsing alongside the current PDF support.
- Provide a FastAPI wrapper around the batch pipeline.
- Cache LLM and GitHub results across runs, not only within a single run.
- Detect duplicate candidates using exact email matching and name-similarity checks.
