"""Orchestrates one question → one contract-compliant response."""
from __future__ import annotations

import logging
import re

from . import formatter, generator, guardrails
from .corpus import load_corpus, load_registry, latest_update_date
from .retriever import BM25Index

log = logging.getLogger("mf-faq.service")

_registry = load_registry()
_chunks, CORPUS_VERSION = load_corpus()
_index = BM25Index(_chunks)
_LATEST = latest_update_date()
L = _registry.links

SCHEME_LIST_TEXT = "HDFC Large Cap, Mid Cap, Small Cap, ELSS Tax Saver and Gold ETF Fund of Fund"
STATEMENT_ATTRS = {"statement", "cas", "capital_gains"}
TOPICS_TEXT = "expense ratio, exit load, minimum SIP, lock-in, riskometer, benchmark, fund managers or scheme documents"


LINK_TITLES = {
    L["amfi_investor"]: "AMFI – Investor Corner",
    L["sebi_investor"]: "SEBI – Investor Website",
    L["factsheet"]: "HDFC Mutual Fund – Factsheets",
    L["request_statement"]: "HDFC Mutual Fund – Request Statement",
    L["ter_report"]: "HDFC Mutual Fund – Total Expense Ratio",
}
for _s in _registry.schemes.values():
    LINK_TITLES[_s.official_url] = f"{_s.name} – Direct Plan (hdfcfund.com)"
    LINK_TITLES[_s.kim_url] = f"KIM – {_s.name} (hdfcfund.com)"


def _reply(kind: str, body: str, url: str, updated: str | None = None, title: str = "") -> dict:
    title = title or LINK_TITLES.get(url, "")
    log.info("response_type=%s", kind)  # never log the question itself (may contain PII)
    return formatter.build(kind, body, url, updated or _LATEST, title)


def _from_chunk(kind: str, body: str, chunk) -> dict:
    return _reply(kind, body, chunk.source_url, chunk.last_updated, chunk.source_title)


def _grounded(question: str, scheme_ids: list[str] | None) -> dict | None:
    """BM25 → LLM → validation. Returns None when nothing verifiable was found."""
    if not generator.enabled():
        return None
    hits = _index.search(question, scheme_ids=scheme_ids, k=5)
    result = generator.generate(question, [c for c, _ in hits])
    if result is None:
        return None
    answer, chunk = result
    return _from_chunk("answer", answer, chunk)


def answer(question: str) -> dict:
    q = re.sub(r"\s+", " ", (question or "")).strip()

    if not q:
        return _reply("clarify", f"Please type a factual question about {SCHEME_LIST_TEXT}.", L["amfi_investor"])

    # 1. Privacy first: nothing containing personal data goes further (not retrieved, not sent to an LLM).
    if guardrails.detect_pii(q):
        return _reply(
            "refusal_pii",
            "For your safety, please don't share personal details such as PAN, Aadhaar, account numbers, OTPs, "
            "email addresses or phone numbers here. I have not stored or processed what you typed. "
            "For account-specific help, contact HDFC Mutual Fund through its official investor service channels.",
            L["sebi_investor"],
        )

    if guardrails.is_greeting(q):
        return _reply(
            "greeting",
            f"Hello! I answer factual questions about {SCHEME_LIST_TEXT}, using only official HDFC MF, AMFI and SEBI sources. "
            "Try asking about an expense ratio, exit load, minimum SIP or the ELSS lock-in.",
            L["amfi_investor"],
        )

    # 2. Advice / opinion / comparison → polite refusal with an educational link.
    if guardrails.is_advice(q):
        return _reply(
            "refusal_advice",
            "I can only share verifiable facts about these schemes, so I can't say whether to invest, which fund is better, "
            "or how they compare. For personalised guidance, please consult a SEBI-registered investment adviser. "
            "AMFI's investor education section explains how to read scheme documents and assess suitability.",
            L["amfi_investor"],
        )

    attribute = guardrails.detect_attribute(q)
    scheme_ids = guardrails.detect_schemes(q, _registry)

    # 3. Performance / returns → factsheet link only (no figures, no calculations).
    if guardrails.is_performance(q) and attribute not in STATEMENT_ATTRS:
        who = _registry.schemes[scheme_ids[0]].name if len(scheme_ids) == 1 else "HDFC Mutual Fund schemes"
        return _reply(
            "performance",
            f"I don't share, compare or calculate returns or NAV movements. "
            f"Official performance data for {who} is published in the HDFC Mutual Fund monthly factsheet.",
            L["factsheet"],
        )

    # 4. Scope checks.
    if not scheme_ids and guardrails.detect_non_mf(q):
        return _reply(
            "out_of_scope",
            "I only answer factual questions about five HDFC Mutual Fund schemes, so I can't help with stock prices, "
            f"IPOs or other products. The schemes I cover are {SCHEME_LIST_TEXT}.",
            L["amfi_investor"],
        )
    if not scheme_ids:
        other = guardrails.detect_out_of_scope(q)
        if other:
            return _reply(
                "out_of_scope",
                f"I only cover five schemes: {SCHEME_LIST_TEXT}. Please ask about one of these. "
                "For other schemes, refer to the respective AMC's official website or AMFI.",
                L["amfi_investor"],
            )
    if len(scheme_ids) > 1 and attribute not in STATEMENT_ATTRS:
        names = " and ".join(_registry.schemes[s].name for s in scheme_ids[:2])
        return _reply(
            "clarify",
            f"Please ask about one scheme at a time (you mentioned {names}), so each answer carries its own official source.",
            _registry.schemes[scheme_ids[0]].official_url,
        )

    # 5. Statement / CAS / capital gains: AMC-level process, scheme name not needed.
    if attribute in STATEMENT_ATTRS:
        card = _index.lookup("general", attribute)
        return _from_chunk("answer", card.text, card)

    # 6. Scheme-specific facts.
    if scheme_ids:
        scheme = _registry.schemes[scheme_ids[0]]
        if attribute:
            card = _index.lookup(scheme.id, attribute)
            if card:
                return _from_chunk("answer", card.text, card)
        grounded = _grounded(q, [scheme.id])
        if grounded:
            return grounded
        if attribute:
            return _reply(
                "not_found",
                f"I couldn't find that detail for {scheme.name} in the official sources I index. "
                f"The scheme's Key Information Memorandum (KIM) lists all its terms.",
                scheme.kim_url,
            )
        return _reply(
            "clarify",
            f"What would you like to know about {scheme.name}? I can share its {TOPICS_TEXT}.",
            scheme.official_url,
        )

    # 7. No scheme named: general fact cards, then grounded search across the corpus.
    if attribute in guardrails.GENERAL_ATTRIBUTE_MAP:
        card = _index.lookup("general", guardrails.GENERAL_ATTRIBUTE_MAP[attribute])
        if card:
            return _from_chunk("answer", card.text, card)
    grounded = _grounded(q, None)
    if grounded:
        return grounded
    if attribute:
        return _reply(
            "clarify",
            f"Which scheme do you mean? I cover {SCHEME_LIST_TEXT}.",
            L["amfi_investor"],
        )
    return _reply(
        "not_found",
        f"I couldn't find a factual answer to that in my official sources. "
        f"I can answer questions about the {TOPICS_TEXT} of {SCHEME_LIST_TEXT}.",
        L["amfi_investor"],
    )


def meta() -> dict:
    return {
        "amc": _registry.amc,
        "schemes": [
            {"id": s.id, "name": s.name, "category": s.category, "official_url": s.official_url}
            for s in _registry.schemes.values()
        ],
        "corpus_version": CORPUS_VERSION,
        "chunks": len(_chunks),
        "last_updated": _LATEST,
        "llm_enabled": generator.enabled(),
        "disclaimer": formatter.config.DISCLAIMER,
    }
