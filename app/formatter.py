"""Enforces the response contract on *every* reply, whatever produced the text:

  * body of at most 3 sentences
  * exactly one citation link
  * footer "Last updated from sources: <date>"
"""
from __future__ import annotations

import re
from datetime import date

from . import config

_URL_RE = re.compile(r"https?://\S+")
_ABBREVIATIONS = ["Mr.", "Ms.", "Mrs.", "Dr.", "Ltd.", "No.", "Rs.", "e.g.", "i.e.", "vs.", "etc.", "approx.", "Pvt."]
_PLACEHOLDER = "\u2063"  # invisible separator used to protect abbreviation dots


def split_sentences(text: str) -> list[str]:
    protected = text
    for abbr in _ABBREVIATIONS:
        protected = protected.replace(abbr, abbr.replace(".", _PLACEHOLDER))
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z₹(\"'0-9])", protected.strip())
    return [p.replace(_PLACEHOLDER, ".").strip() for p in parts if p.strip()]


def human_date(iso: str) -> str:
    try:
        return date.fromisoformat(iso).strftime("%d %b %Y")
    except ValueError:
        return iso


def build(kind: str, body: str, source_url: str, last_updated_iso: str, source_title: str = "") -> dict:
    clean = _URL_RE.sub("", body)
    clean = re.sub(r"\s{2,}", " ", clean).strip()
    sentences = split_sentences(clean)[: config.MAX_SENTENCES]
    answer = " ".join(sentences)
    if answer and answer[-1] not in ".!?":
        answer += "."
    footer = f"Last updated from sources: {human_date(last_updated_iso)}"
    return {
        "type": kind,
        "answer": answer,
        "source_url": source_url,
        "source_title": source_title,
        "last_updated": last_updated_iso,
        "footer": footer,
        "text": f"{answer}\n\nSource: {source_url}\n{footer}",
        "disclaimer": config.DISCLAIMER,
    }
