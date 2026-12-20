"""Optional grounded generation via any OpenAI-compatible chat endpoint.

The LLM is only used when (a) an API key is configured and (b) no curated fact card
answers the question directly. Its output is accepted only if it passes validation:
  * it cites one of the chunk ids it was given,
  * every number it states appears in that chunk,
  * it contains no advisory language.
Otherwise the caller falls back to "not found". The LLM never sees PII (guardrails run first).
"""
from __future__ import annotations

import json
import logging
import re

import httpx

from . import config
from .corpus import Chunk

log = logging.getLogger("mf-faq.generator")

SYSTEM_PROMPT = """You are a facts-only FAQ assistant for HDFC Mutual Fund schemes.
Rules:
- Answer ONLY from the CONTEXT passages. If the answer is not explicitly in them, reply NOT_FOUND.
- Never give investment advice, opinions, recommendations, comparisons, return figures or predictions.
- At most 3 short sentences. No URLs in the answer. Keep exact figures and dates as written.
- Respond with JSON only: {"answer": "<text or NOT_FOUND>", "chunk_id": "<id of the single passage you used>"}"""

_ADVISORY_WORDS = re.compile(r"\b(recommend|should (you|invest)|better|best|good investment|we suggest|ideal for you)\b", re.I)
_NUM = re.compile(r"\d[\d,]*\.?\d*")


def enabled() -> bool:
    return bool(config.LLM_API_KEY)


def _numbers(text: str) -> set[str]:
    return {n.replace(",", "").rstrip(".") for n in _NUM.findall(text)}


def generate(question: str, chunks: list[Chunk]) -> tuple[str, Chunk] | None:
    if not enabled() or not chunks:
        return None
    context = "\n\n".join(f"[{c.id}] {c.text[:1500]}" for c in chunks)
    payload = {
        "model": config.LLM_MODEL,
        "temperature": 0,
        "max_tokens": 220,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"CONTEXT:\n{context}\n\nQUESTION: {question}"},
        ],
    }
    try:
        r = httpx.post(
            f"{config.LLM_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {config.LLM_API_KEY}"},
            json=payload,
            timeout=config.LLM_TIMEOUT_S,
        )
        r.raise_for_status()
        content = r.json()["choices"][0]["message"]["content"]
        data = json.loads(content)
    except Exception as exc:  # network, quota, bad JSON -> deterministic fallback
        log.warning("LLM call failed: %s", type(exc).__name__)
        return None

    answer = str(data.get("answer", "")).strip()
    chunk_id = str(data.get("chunk_id", "")).strip()
    if not answer or answer.upper().startswith("NOT_FOUND"):
        return None
    chosen = next((c for c in chunks if c.id == chunk_id), None)
    if chosen is None:
        return None
    if not _numbers(answer) <= _numbers(chosen.text):
        log.info("LLM answer rejected: number not present in cited chunk")
        return None
    if _ADVISORY_WORDS.search(answer):
        log.info("LLM answer rejected: advisory language")
        return None
    return answer, chosen
