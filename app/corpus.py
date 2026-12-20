"""Loads the scheme registry and the document corpus.

Two layers:
  * corpus_seed.json     – curated, atomic "fact cards" taken from official pages
                           (each card = one fact + one source URL + date).
  * corpus_ingested.json – optional raw passages produced by scripts/ingest.py from
                           the official URLs in data/sources.json. Used only when an
                           LLM is configured, because raw PDF text is not quotable as-is.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache

from . import config


@dataclass(frozen=True)
class Scheme:
    id: str
    name: str
    category: str
    aliases: tuple[str, ...]
    official_url: str
    kim_url: str
    sid_url: str
    groww_reference_url: str


@dataclass
class Chunk:
    id: str
    kind: str  # "fact" | "passage"
    scheme_id: str  # scheme id or "general"
    attribute: str | None
    text: str
    source_url: str
    source_title: str
    last_updated: str
    tokens: list[str] = field(default_factory=list, repr=False)


@dataclass
class Registry:
    amc: str
    schemes: dict[str, Scheme]
    links: dict[str, str]


@lru_cache(maxsize=1)
def load_registry() -> Registry:
    raw = json.loads(config.SCHEMES_FILE.read_text(encoding="utf-8"))
    schemes = {
        s["id"]: Scheme(
            id=s["id"],
            name=s["name"],
            category=s["category"],
            aliases=tuple(a.lower() for a in s["aliases"]),
            official_url=s["official_url"],
            kim_url=s["kim_url"],
            sid_url=s["sid_url"],
            groww_reference_url=s["groww_reference_url"],
        )
        for s in raw["schemes"]
    }
    return Registry(amc=raw["amc"], schemes=schemes, links=raw["general_links"])


def _read_chunks(path, default_kind: str) -> tuple[list[Chunk], str | None]:
    if not path.exists():
        return [], None
    raw = json.loads(path.read_text(encoding="utf-8"))
    chunks = [
        Chunk(
            id=c["id"],
            kind=c.get("kind", default_kind),
            scheme_id=c["scheme_id"],
            attribute=c.get("attribute"),
            text=c["text"],
            source_url=c["source_url"],
            source_title=c.get("source_title", ""),
            last_updated=c["last_updated"],
        )
        for c in raw["chunks"]
    ]
    return chunks, raw.get("corpus_version")


@lru_cache(maxsize=1)
def load_corpus() -> tuple[list[Chunk], str]:
    seed, version = _read_chunks(config.SEED_CORPUS_FILE, "fact")
    ingested, _ = _read_chunks(config.INGESTED_CORPUS_FILE, "passage")
    return seed + ingested, version or "unknown"


def latest_update_date() -> str:
    chunks, _ = load_corpus()
    return max((c.last_updated for c in chunks), default="unknown")
