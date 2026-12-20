"""Lightweight lexical retrieval (Okapi BM25) with metadata filters.

No embedding model or vector DB is needed: the corpus is small, domain vocabulary is
precise ("exit load", "benchmark", "TER"), and lexical matching keeps results explainable.
Scheme and attribute filters come from guardrails.detect_* before scoring.
"""
from __future__ import annotations

import math
import re
from collections import Counter

from .corpus import Chunk

_STOP = set(
    "a an the of for to in on at is are was were be by with and or what whats what's how do does "
    "i my me can you your this that it its hdfc fund funds scheme schemes plan direct growth mutual "
    "please tell about which who when where there any much many".split()
)
_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOP]


class BM25Index:
    def __init__(self, chunks: list[Chunk], k1: float = 1.4, b: float = 0.75):
        self.chunks = chunks
        self.k1, self.b = k1, b
        for c in chunks:
            c.tokens = tokenize(c.text)
        self.avgdl = sum(len(c.tokens) for c in chunks) / max(len(chunks), 1)
        df: Counter = Counter()
        for c in chunks:
            df.update(set(c.tokens))
        n = len(chunks)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def _score(self, q: list[str], c: Chunk) -> float:
        tf = Counter(c.tokens)
        dl = len(c.tokens) or 1
        s = 0.0
        for t in q:
            if t not in tf:
                continue
            f = tf[t]
            s += self.idf.get(t, 0) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
        return s

    def search(
        self,
        query: str,
        scheme_ids: list[str] | None = None,
        kinds: tuple[str, ...] = ("fact", "passage"),
        attribute: str | None = None,
        k: int = 5,
    ) -> list[tuple[Chunk, float]]:
        q = tokenize(query)
        out = []
        for c in self.chunks:
            if c.kind not in kinds:
                continue
            if scheme_ids is not None and c.scheme_id not in scheme_ids:
                continue
            s = self._score(q, c)
            if attribute and c.attribute == attribute:
                s += 5.0  # metadata boost
            if s > 0:
                out.append((c, s))
        out.sort(key=lambda x: x[1], reverse=True)
        return out[:k]

    def lookup(self, scheme_id: str, attribute: str) -> Chunk | None:
        for c in self.chunks:
            if c.kind == "fact" and c.scheme_id == scheme_id and c.attribute == attribute:
                return c
        return None
