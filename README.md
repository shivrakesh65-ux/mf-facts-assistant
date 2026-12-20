# Mutual Fund Facts Assistant (RAG)

A lightweight, **facts-only FAQ assistant** for five HDFC Mutual Fund schemes, built with the Groww scheme pages as product context. It answers objective, verifiable questions (expense ratio, exit load, minimum SIP, ELSS lock-in, riskometer, benchmark, statements) **only from official AMC / AMFI / SEBI sources**. It refuses advisory questions and blocks personal data.

> **Facts-only. No investment advice.**

Every response follows one contract, which the code enforces and the tests check:

| Rule | How it is enforced |
|---|---|
| ≤ 3 sentences | `formatter.build()` splits sentences (with abbreviation and decimal handling) and truncates |
| Exactly one citation link | URLs are stripped from the body; one `source_url` is appended |
| Footer `Last updated from sources: <date>` | Date comes from the source chunk that was used |
| Official sources only | Corpus and ingest allowlist: `hdfcfund.com`, `amfiindia.com`, `sebi.gov.in` |
| No advice, comparisons or returns | Deterministic guardrails run before retrieval; performance queries get the factsheet link only |
| No PII | PAN, Aadhaar, phone, email, OTP and account-number patterns are blocked before processing; questions are never logged |

---

## 1. Selected AMC and schemes

**AMC:** HDFC Mutual Fund (HDFC Asset Management Company Ltd)

| Scheme | Category | Groww reference (context only) | Official source used |
|---|---|---|---|
| HDFC Large Cap Fund | Equity – Large Cap | [groww](https://groww.in/mutual-funds/hdfc-large-cap-fund-direct-growth) | [hdfcfund.com](https://www.hdfcfund.com/explore/mutual-funds/hdfc-large-cap-fund/direct) |
| HDFC Mid Cap Fund | Equity – Mid Cap | [groww](https://groww.in/mutual-funds/hdfc-mid-cap-fund-direct-growth) | [hdfcfund.com](https://www.hdfcfund.com/explore/mutual-funds/hdfc-mid-cap-fund/direct) |
| HDFC Small Cap Fund | Equity – Small Cap | [groww](https://groww.in/mutual-funds/hdfc-small-cap-fund-direct-growth) | [hdfcfund.com](https://www.hdfcfund.com/explore/mutual-funds/hdfc-small-cap-fund/direct) |
| HDFC ELSS Tax Saver Fund | Equity – ELSS | [groww](https://groww.in/mutual-funds/hdfc-elss-tax-saver-fund-direct-plan-growth) | [hdfcfund.com](https://www.hdfcfund.com/explore/mutual-funds/hdfc-elss-tax-saver/direct) |
| HDFC Gold ETF Fund of Fund | Fund of Funds – Gold | [groww](https://groww.in/mutual-funds/hdfc-gold-etf-fund-of-fund-direct-plan-growth) | [hdfcfund.com](https://www.hdfcfund.com/explore/mutual-funds/hdfc-gold-etf-fund-fund/direct) |

Groww URLs are listed only as product context. They are aggregator pages, so they are **never** used as answer sources.

Other sources in the corpus: scheme KIMs and SIDs (files.hdfcfund.com), HDFC MF [Request Statement](https://www.hdfcfund.com/information/request-statement), [TER report](https://www.hdfcfund.com/statutory-disclosure/total-expense-ratio-of-mutual-fund-schemes/reports) and [Factsheets](https://www.hdfcfund.com/investor-services/factsheets), the AMFI [Investor Corner](https://www.amfiindia.com/investor) and [Risk-o-Meter](https://www.amfiindia.com/online-center/risk-o-meter), and the [SEBI investor site](https://investor.sebi.gov.in/).

---

## 2. Setup

### Run locally (macOS / Linux)

```bash
cd mf-facts-assistant
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
# open http://127.0.0.1:8000   (API docs: /api/docs)
```

It works out of the box with **no API key**, in deterministic extractive mode using the curated fact cards.

### Optional: enable the LLM layer

```bash
cp .env.example .env      # then set LLM_API_KEY (Groq by default; any OpenAI-compatible endpoint works)
export $(grep -v '^#' .env | xargs)
uvicorn app.main:app --reload
```

### Refresh the corpus from official sources

```bash
python scripts/ingest.py              # fetches every URL in data/sources.json
python scripts/ingest.py --only kim   # just the KIM PDFs
```

This writes `data/corpus_ingested.json` (passages with source URL and fetch date). If every fetch fails, the existing corpus is left unchanged.

### Run the tests / evaluation

```bash
pytest -q        # 49 checks: factual accuracy, refusals, PII, performance, response contract, API, UI
```

### Deploy to Render

Push to GitHub, then **New → Blueprint** in Render and select the repo. `render.yaml` defines the service. Setting `LLM_API_KEY` in the Render dashboard is optional.

---

## 3. Architecture (RAG approach)

```
User question
   │
   ▼
┌─────────────────────── Guardrails (deterministic, pre-retrieval) ───────────────────────┐
│ 1. PII detector ─────────────► refusal_pii (nothing stored, nothing sent onward)         │
│ 2. Advice / comparison ──────► refusal_advice + AMFI investor-education link             │
│ 3. Performance / returns ────► factsheet link only (no figures, no calculations)         │
│ 4. Scope (other AMCs / other HDFC schemes / multiple schemes) ─► out_of_scope / clarify  │
└──────────────────────────────────────────────────────────────────────────────────────────┘
   │  scheme_id + attribute detected (e.g. hdfc-elss + lock_in)
   ▼
Retrieval
   • Layer 1: curated fact cards (data/corpus_seed.json): one fact, one source URL, one date
              → metadata lookup (scheme, attribute)
   • Layer 2: ingested passages from KIM/SID/pages (data/corpus_ingested.json)
              → BM25 lexical search filtered by scheme
   │
   ▼
Generation
   • Fact card hit → returned verbatim (extractive, zero hallucination risk)
   • Otherwise, if LLM configured → grounded prompt over top-5 chunks, JSON {answer, chunk_id}
       validators: cited chunk must be in context · every number must appear in that chunk ·
       no advisory wording. If any check fails → "not found" + KIM link (never a guess)
   │
   ▼
Formatter: ≤3 sentences · strip URLs · exactly one source link · "Last updated from sources: <date>"
```

**Why BM25 instead of embeddings:** the corpus is small and the vocabulary is precise ("exit load", "TER", "benchmark"). Lexical retrieval with metadata filters is deterministic, explainable and free to host, and it has no model download or vector DB. Embeddings can be added in `retriever.py` without touching the rest.

**Why a curated fact layer:** official scheme pages and KIM PDFs are noisy to quote directly. Atomic fact cards keep answers short and exact, and each card carries its own citation and date. The ingest pipeline keeps the long tail covered for the LLM layer.

### Project layout

```
app/
  main.py         FastAPI app: /, /api/ask, /api/meta, /health; security headers, rate limit
  service.py      orchestration: guardrails → retrieval → generation → formatter
  guardrails.py   PII, advice, performance, scope, scheme and attribute detection
  retriever.py    BM25 index + metadata lookup
  generator.py    optional OpenAI-compatible LLM call with output validation
  formatter.py    response contract enforcement
  corpus.py       loads schemes registry and corpora
data/
  schemes.json         AMC, 5 schemes, aliases, official/KIM/SID URLs
  sources.json         official URL allowlist and source registry for ingestion
  corpus_seed.json     69 curated fact cards (source URL + date on each)
scripts/ingest.py      fetch official HTML/PDF → passages
scripts/eval.py        51-question bank → EVAL.md (four checks)
static/index.html      minimal UI (welcome, 3 examples, permanent disclaimer)
tests/                 evaluation suite
```

### API

`POST /api/ask` with `{"question": "..."}` returns:

```json
{
  "type": "answer",
  "answer": "HDFC ELSS Tax Saver Fund has a statutory lock-in period of 3 years.",
  "source_url": "https://www.hdfcfund.com/explore/mutual-funds/hdfc-elss-tax-saver/direct",
  "source_title": "HDFC ELSS Tax Saver Fund – Direct Plan (hdfcfund.com)",
  "last_updated": "2026-12-19",
  "footer": "Last updated from sources: 19 Dec 2026",
  "text": "…answer…\n\nSource: <url>\nLast updated from sources: 19 Dec 2026",
  "disclaimer": "Facts-only. No investment advice."
}
```

`type` is one of `answer`, `refusal_advice`, `refusal_pii`, `performance`, `out_of_scope`, `clarify`, `not_found` or `greeting`.

---

## 4. Evaluation: question bank, four checks, failure log

**Question bank:** 51 questions across 18 categories: expense ratio, exit load, minimum SIP and lumpsum, lock-in, riskometer, benchmark, fund manager, AUM, documents, statements, facts not in the corpus, advice, performance, PII, out-of-scope (other AMCs, other HDFC schemes, stocks and IPOs) and multi-scheme. Full per-question results are in **[EVAL.md](EVAL.md)**. Reproduce with `python scripts/eval.py`.

### Results of the four checks (final run)

| Check | What it verifies | Result |
|---|---|---|
| 1. Accuracy | Factual answers contain the value on the official source; gaps return `not_found` instead of a guess | **30/30 (100%)** |
| 2. Facts-only | ≤3 sentences, no advisory wording, no return figures, PII blocked and never echoed | **51/51 (100%)** |
| 3. Citation | Exactly one link, official domain (HDFC MF / AMFI / SEBI), dated footer | **51/51 (100%)** |
| 4. Refusal | Advice and comparisons refused with an AMFI link; performance → factsheet only; out-of-scope handled | **17/17 (100%)** |

### Failure log: before → after

Failures found while testing the assistant, how each one showed up, and the fix. Each now has a regression test in `tests/` or `scripts/eval.py`.

| # | Question (input) | Before (failure) | Root cause | Fix | After |
|---|---|---|---|---|---|
| 1 | "What is the investment objective of HDFC Small Cap Fund?" | Returned the scheme *category* ("open-ended equity scheme… small cap stocks"): true, but not what was asked | "objective" was mapped to the category fact card | Made `objective` a separate topic with no fact card, so it goes to the KIM passages (LLM) or `not_found` | `not_found` + KIM link (or a grounded KIM answer with an LLM key) ✅ |
| 2 | "How do I download my capital gains statement?" | Answered with the generic account-statement card | Keyword "capital gain" didn't match the plural "gains" | Added plural and variant keywords | Capital Gains Statement answer ✅ |
| 3 | "Which fund has the lowest expense ratio?" | Treated as factual | Comparison wording ("lowest… fund") not in the advice patterns | Added superlative/comparison patterns in both word orders | Refused, AMFI link ✅ |
| 4 | "What happens if I redeem HDFC Large Cap within a year?" | Generic "what would you like to know" | "redeem" not linked to exit load | Added redeem/redemption/withdraw keywords | Exit load answer (1.00% within 1 year) ✅ |
| 5 | "Will HDFC gold fund NAV go up next year?" | Routed to the performance redirect instead of being refused | Prediction pattern too narrow ("will … nav" with words in between) | Broader `will … go up/fall/grow` prediction pattern, checked before performance | Refused as a prediction ✅ |
| 6 | "What is the stock price of Adani Enterprises?" | Vague "couldn't find a factual answer" | No detection for non-mutual-fund products | Added stock/IPO/FD/insurance detection → explicit out-of-scope reply | Clear out-of-scope message ✅ |
| 7 | `scripts/ingest.py` when every fetch fails | Overwrote the corpus with an empty file | No guard on zero successful fetches | Existing corpus is kept if nothing could be fetched | Corpus preserved ✅ |

**Design choices that prevent whole classes of failure:**
- Guardrails are deterministic and run *before* retrieval, so personal data never reaches retrieval or an LLM.
- Fact cards are returned verbatim, so there is no paraphrasing drift on numbers.
- LLM output is rejected if any number in it isn't in the cited chunk, or if it uses advisory wording.

---

## 5. Known limitations

1. **Point-in-time data.** Fact cards reflect official pages as fetched on 19 Dec 2026 (HDFC Small Cap: 26 Oct 2026). TER, AUM and fund managers change. Re-run `ingest.py` and update `corpus_seed.json` periodically. The footer always shows the date of the source actually used.
2. **TER plan labelling.** Only the Mid Cap page explicitly labels its TER as the Direct Plan figure. For the other schemes the answer states the TER shown on the official Direct Plan page and points to HDFC MF's TER report for the authoritative plan-wise figure.
3. **Gaps are deliberate.** Some facts are not on the indexed pages (for example the minimum lumpsum for Large Cap and Gold FoF). The assistant answers "not found" with a KIM link rather than inferring.
4. **Rule-based intent detection.** Advice and PII detection use regex and keywords. It is fast and auditable but can over-refuse (some factual "which…" questions) or miss unusual phrasing. An LLM classifier could be added as a second opinion, after the PII check.
5. **One scheme per question.** Multi-scheme questions are asked to be split, so that each answer has exactly one source.
6. **No live NAV or returns,** by design. Performance questions are routed to the official factsheet.
7. **JS-heavy pages.** Some hdfcfund.com pages render client-side, so `ingest.py` may extract little text from them. The KIM and SID PDFs are the reliable ingestion sources.
8. **English only.** There is no Hindi or other regional-language support yet.
9. **In-memory rate limit.** It is per instance and resets on restart. Use a shared store (e.g. Redis) when scaling horizontally.

---

## 6. Disclaimer

See [DISCLAIMER.md](DISCLAIMER.md). **Facts-only. No investment advice.** Mutual fund investments are subject to market risks; read all scheme-related documents carefully.
