"""Configuration values for scoring, external services, concurrency, and paths."""

import os
from dotenv import load_dotenv

load_dotenv()

# --- Score weights (must sum to 100 per BUILD_SPEC.md section 7) ---
WEIGHT_AI_PROJECT_DEPTH = 40
WEIGHT_PYTHON_BACKEND = 30
WEIGHT_CLOUD_FULLSTACK = 15
WEIGHT_GITHUB = 10
WEIGHT_ENGINEERING_DEPTH = 5

# --- LLM ---
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_TIMEOUT_SECONDS = 30
LLM_API_KEY = os.getenv("OPENAI_API_KEY")

# --- GitHub ---
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")  # optional — raises rate limit if present
GITHUB_TIMEOUT_SECONDS = 5
GITHUB_API_BASE = "https://api.github.com"

# --- Concurrency ---
MAX_CONCURRENT_TASKS = int(os.getenv("MAX_CONCURRENT_TASKS", "6"))

# --- Eligibility keyword lists (BUILD_SPEC.md section 4) ---
PYTHON_KEYWORDS = ["python"]
AI_AGENTIC_KEYWORDS = ["langchain", "langgraph", "google adk", "llamaindex", "rag", "retrieval-augmented", "retrieval augmented", "embeddings", "vector search", "vector database", "tool-calling", "tool calling", "multi-agent", "multi agent", "agentic", "agent workflow", "evaluation pipeline"]

# --- Engineering depth keywords (deterministic scan, scorer.py) ---
ENGINEERING_DEPTH_KEYWORDS = ["test", "pytest", "unittest", "cache", "caching", "redis", "queue", "celery", "async", "asyncio", "observability", "logging", "monitoring", "concurrency", "concurrent", "rate limit", "retry", "failure handling", "docker", "ci/cd", "github actions"]

# --- Paths ---
DEFAULT_INPUT_DIR = "./resumes"
DEFAULT_OUTPUT_PATH = "./output/results.json"
