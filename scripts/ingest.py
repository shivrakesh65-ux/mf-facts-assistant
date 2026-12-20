#!/usr/bin/env python3
"""Refresh the passage corpus from official sources only.

Reads data/sources.json, fetches each URL (HTML pages and PDFs such as KIM/SID),
extracts text, splits it into overlapping passages and writes data/corpus_ingested.json.

* Only domains in "allowed_domains" are fetched (HDFC MF, AMFI, SEBI). Anything else is skipped.
* Each passage keeps its source URL and the fetch date, which becomes the
  "Last updated from sources" footer when that passage is used.
* Passages are used by the optional LLM layer; the curated fact cards in
  data/corpus_seed.json remain the primary source for structured answers.

Usage:  python scripts/ingest.py            # fetch everything
        python scripts/ingest.py --only kim # only one doc_type
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources.json"
OUT = ROOT / "data" / "corpus_ingested.json"

CHUNK_CHARS = 900
OVERLAP = 150
MAX_PDF_PAGES = 40
UA = "Mozilla/5.0 (compatible; MF-Facts-Assistant/1.0; educational project)"


def allowed(url: str, domains: list[str]) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in domains)


def html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "svg", "form"]):
        tag.decompose()
    return soup.get_text(" ", strip=True)


def pdf_to_text(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    pages = reader.pages[:MAX_PDF_PAGES]
    return " ".join((p.extract_text() or "") for p in pages)


def chunk(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    out, i = [], 0
    while i < len(text):
        piece = text[i : i + CHUNK_CHARS]
        if len(piece) > 120:
            out.append(piece)
        i += CHUNK_CHARS - OVERLAP
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="restrict to one doc_type (scheme_page, kim, sid, ...)")
    args = ap.parse_args()

    cfg = json.loads(SOURCES.read_text())
    domains = cfg["allowed_domains"]
    today = date.today().isoformat()
    chunks, ok, failed = [], 0, 0

    with httpx.Client(headers={"User-Agent": UA}, timeout=45, follow_redirects=True) as client:
        for src in cfg["sources"]:
            if args.only and src["doc_type"] != args.only:
                continue
            url = src["url"]
            if not allowed(url, domains):
                print(f"SKIP (domain not allowed): {url}")
                continue
            try:
                r = client.get(url)
                r.raise_for_status()
                if not allowed(str(r.url), domains):
                    print(f"SKIP (redirected off allowlist): {url}")
                    continue
                is_pdf = "pdf" in r.headers.get("content-type", "") or url.lower().split("?")[0].endswith(".pdf")
                text = pdf_to_text(r.content) if is_pdf else html_to_text(r.text)
            except Exception as exc:
                failed += 1
                print(f"FAIL {src['doc_type']:<14} {src['scheme_id']:<16} {type(exc).__name__}: {exc}")
                continue
            pieces = chunk(text)
            for n, piece in enumerate(pieces):
                chunks.append({
                    "id": f"{src['scheme_id']}:{src['doc_type']}:{n}",
                    "kind": "passage",
                    "scheme_id": src["scheme_id"],
                    "attribute": None,
                    "text": piece,
                    "source_url": url,
                    "source_title": src["title"],
                    "last_updated": today,
                })
            ok += 1
            print(f"OK   {src['doc_type']:<14} {src['scheme_id']:<16} {len(pieces):>4} passages")

    if not ok:
        print("\nNo source could be fetched; existing corpus left unchanged.")
        return 1
    OUT.write_text(json.dumps({"corpus_version": f"ingested-{today}", "chunks": chunks}, ensure_ascii=False, indent=1))
    print(f"\nWrote {len(chunks)} passages from {ok} sources ({failed} failed) -> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
