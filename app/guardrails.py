"""Query classification: privacy, advice, performance, scope, scheme and attribute.

Everything here is deterministic (regex/keyword) so the safety decisions never depend
on an LLM, and run *before* any text could leave the server.
"""
from __future__ import annotations

import re

from .corpus import Registry

# ---------------------------------------------------------------- privacy (PII)
_PII_PATTERNS: dict[str, re.Pattern] = {
    "PAN": re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", re.I),
    "Aadhaar": re.compile(r"\b[2-9]\d{3}[\s-]?\d{4}[\s-]?\d{4}\b"),
    "email address": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "phone number": re.compile(r"(?:\+?91[\s-]?)?\b[6-9]\d{9}\b"),
    "OTP": re.compile(r"\b(?:otp|one[\s-]?time[\s-]?password)\b\D{0,20}\d{4,8}", re.I),
    "account number": re.compile(r"\b\d{9,18}\b"),
}


def detect_pii(text: str) -> list[str]:
    """Return the kinds of personal data found (never the values themselves)."""
    return [kind for kind, pat in _PII_PATTERNS.items() if pat.search(text)]


# ---------------------------------------------------------------- advice / opinion
_ADVICE_PATTERNS = [
    r"\bshould i\b", r"\bshall i\b", r"\bcan i invest\b", r"\bmust i\b",
    r"\bis (it|this|hdfc[\w\s]*?) (a )?(good|bad|safe|wise|right|worth)",
    r"\bworth (it|investing|buying)\b",
    r"\b(better|best|safest|ideal)\b(?!\s+(way|place|method))",
    r"\bgood (fund|scheme|investment|option|choice|time)\b",
    r"\bwhich (one|fund|scheme|plan)\b.{0,40}\b(choose|pick|invest|buy|go for|prefer|opt)\b",
    r"\b(lowest|highest|cheapest|least|most)\b.{0,40}\b(fund|scheme|among|of the)\b",
    r"\b(fund|scheme|one)\b.{0,40}\b(lowest|highest|cheapest|least expensive)\b",
    r"\brecommend", r"\bsuggest", r"\badvi[cs]e\b", r"\bopinion\b",
    r"\b(buy|sell|hold|exit|redeem|switch|stop)\b.{0,30}\b(now|today|or not)\b",
    r"\b(vs\.?|versus|compare|comparison|compared)\b",
    r"\bwill (it|the fund|nav|the nav|market|this fund)\b.{0,30}\b(go up|rise|fall|grow|perform|crash|beat)",
    r"\bwill\b.{0,40}\b(go up|go down|rise|fall|grow|crash|increase|decrease|double)\b",
    r"\b(predict|prediction|forecast|future returns?|expected returns?|target price)\b",
    r"\bhow much (should|to|can) (i )?invest\b",
    r"\b(allocat\w*|rebalanc\w*)\b",
    r"\b(suitable|right|good) for me\b",
    r"\bsafe to invest\b",
]
_ADVICE_RE = re.compile("|".join(_ADVICE_PATTERNS), re.I)

# ---------------------------------------------------------------- performance / returns
_PERF_RE = re.compile(
    r"\b(returns?|performance|performed|perform|cagr|xirr|annuali[sz]ed|nav|historical|"
    r"how much (will|would|did)|grown|growth of|gain(ed)? (in|over)|calculate|calculator|"
    r"\d+\s*(y|yr|yrs|year|years)\s+return)\b",
    re.I,
)

# ---------------------------------------------------------------- greetings
_GREETING_RE = re.compile(r"^\s*(hi|hello|hey|namaste|good (morning|afternoon|evening)|thanks|thank you|help)\W*$", re.I)

# ---------------------------------------------------------------- out of scope
_OTHER_AMCS = [
    "sbi", "icici", "axis", "kotak", "nippon", "aditya birla", "uti", "mirae", "dsp", "tata",
    "parag parikh", "ppfas", "quant", "motilal", "franklin", "invesco", "canara", "edelweiss",
    "bandhan", "hsbc", "sundaram", "whiteoak", "white oak", "baroda", "lic mf", "pgim", "union",
    "mahindra", "groww mutual", "navi", "zerodha", "360 one", "bajaj finserv", "helios", "old bridge",
]
_OTHER_HDFC_SCHEMES = [
    "flexi cap", "flexicap", "balanced advantage", "focused", "value fund", "liquid", "hybrid",
    "arbitrage", "infrastructure", "debt", "gilt", "corporate bond", "pharma", "banking",
    "multi cap", "multicap", "multi asset", "defence", "innovation", "silver", "retirement",
    "children", "overnight", "money market", "dividend yield", "business cycle", "manufacturing",
    "transportation", "technology", "nifty 50 index fund", "sensex", "equity savings",
]

# ---------------------------------------------------------------- attributes
# Order matters: most specific first.
_ATTRIBUTE_KEYWORDS: list[tuple[str, list[str]]] = [
    ("capital_gains", ["capital gain", "capital gains", "capital-gain", "capital-gains", "realized gain", "realized gains", "realised gain", "realised gains", "tax statement", "tax report", "cg statement"]),
    ("cas", ["consolidated account statement", "cas"]),
    ("statement", ["statement", "soa", "account summary"]),
    ("expense_ratio", ["expense ratio", "ter", "expense", "expenses", "charges", "fee", "fees", "cost"]),
    ("exit_load", ["exit load", "exit-load", "load", "redemption charge", "withdrawal charge", "penalty", "redeem", "redeemed", "redemption", "withdraw"]),
    ("lock_in", ["lock-in", "lock in", "lockin", "locked"]),
    ("min_sip", ["sip"]),
    ("min_lumpsum", ["lumpsum", "lump sum", "lump-sum", "one time", "one-time", "minimum investment", "minimum amount", "additional purchase", "minimum application"]),
    ("riskometer", ["riskometer", "risk-o-meter", "risk o meter", "risk level", "risk", "risky"]),
    ("benchmark", ["benchmark", "index", "tracks"]),
    ("fund_manager", ["fund manager", "manager", "managed by", "manages", "who runs"]),
    ("aum", ["aum", "fund size", "assets under management", "corpus size", "size of the fund"]),
    ("inception", ["inception", "launch", "launched", "start date", "started"]),
    ("documents", ["kim", "sid", "scheme information document", "key information memorandum", "offer document", "scheme document"]),
    ("plans", ["plans", "options", "idcw", "growth option", "dividend option", "direct plan", "regular plan"]),
    ("objective", ["objective", "investment objective", "aim of the fund", "goal of the fund"]),
    ("category", ["category", "type of fund", "what kind", "what type", "invests in", "what is hdfc", "about"]),
]

# attributes answerable without a scheme name (general fact cards)
GENERAL_ATTRIBUTE_MAP = {
    "statement": "statement",
    "cas": "cas",
    "capital_gains": "capital_gains",
    "riskometer": "riskometer_scale",
    "lock_in": "elss_lockin",
    "expense_ratio": "expense_ratio_definition",
}


def _contains(text: str, phrase: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(phrase)}(?![\w-])", text) is not None


def detect_schemes(text: str, registry: Registry) -> list[str]:
    t = text.lower()
    found = []
    for sid, s in registry.schemes.items():
        if any(_contains(t, a) for a in s.aliases):
            found.append(sid)
    return found


_NON_MF_RE = re.compile(
    r"\b(stock|stocks|share price|shares of|equity share|ipo|nifty level|sensex level|crypto|bitcoin|"
    r"fixed deposit|\bfd\b|insurance|demat|trading account|f&o|futures|options trading)\b",
    re.I,
)


def detect_non_mf(text: str) -> bool:
    """Questions about stocks, IPOs, FDs, insurance etc. — outside a mutual fund FAQ."""
    return _NON_MF_RE.search(text) is not None


def detect_out_of_scope(text: str) -> str | None:
    t = text.lower()
    for amc in _OTHER_AMCS:
        if _contains(t, amc):
            return amc
    for name in _OTHER_HDFC_SCHEMES:
        if _contains(t, name):
            return name
    return None


def detect_attribute(text: str) -> str | None:
    t = text.lower()
    for attr, kws in _ATTRIBUTE_KEYWORDS:
        if any(_contains(t, k) for k in kws):
            return attr
    return None


def is_advice(text: str) -> bool:
    return _ADVICE_RE.search(text) is not None


def is_performance(text: str) -> bool:
    return _PERF_RE.search(text) is not None


def is_greeting(text: str) -> bool:
    return _GREETING_RE.match(text) is not None
