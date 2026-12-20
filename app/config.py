"""Runtime configuration (environment variables only; no secrets in code)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"

SCHEMES_FILE = DATA_DIR / "schemes.json"
SEED_CORPUS_FILE = DATA_DIR / "corpus_seed.json"
INGESTED_CORPUS_FILE = DATA_DIR / "corpus_ingested.json"

# Optional LLM layer. Any OpenAI-compatible chat-completions endpoint works
# (Groq, OpenAI, Together, a local Ollama server, ...). Leave LLM_API_KEY empty
# to run in deterministic extractive mode.
LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
LLM_TIMEOUT_S = float(os.getenv("LLM_TIMEOUT_S", "20"))

MAX_QUESTION_CHARS = 500
MAX_SENTENCES = 3

DISCLAIMER = "Facts-only. No investment advice."
