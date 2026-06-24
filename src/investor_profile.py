"""Investor Profile Module (brief section 4.1).

Captures investor preferences and parses free-text queries such as:
    "I want to invest 5 million PKR for 5 years with medium risk."
    "Suggest a diversified portfolio with expected return above 30%."
    "Avoid high-risk technology stocks."
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

RISK_LEVELS = ("low", "medium", "high")


@dataclass
class InvestorProfile:
    amount: float = 5_000_000.0          # PKR
    duration_years: int = 5
    risk_appetite: str = "medium"         # low | medium | high
    target_return: float = 0.30           # annual decimal
    preferred_sectors: list[str] = field(default_factory=list)
    excluded_sectors: list[str] = field(default_factory=list)
    max_weight_per_stock: float = 0.30    # diversification constraint
    min_holdings: int = 4                 # at least N stocks

    # ------------------------------------------------------------------
    # Risk appetite helpers -> drive the utility risk-aversion coefficient
    # ------------------------------------------------------------------
    @property
    def risk_aversion(self) -> float:
        return {"low": 2.5, "medium": 1.2, "high": 0.4}[self.risk_appetite]

    @property
    def max_portfolio_volatility(self) -> float:
        """Soft cap on annual portfolio volatility used as a CSP constraint."""
        return {"low": 0.22, "medium": 0.32, "high": 0.50}[self.risk_appetite]

    def summary(self) -> str:
        pref = ", ".join(self.preferred_sectors) or "—"
        excl = ", ".join(self.excluded_sectors) or "—"
        return (
            f"Amount: {self.amount:,.0f} PKR | Duration: {self.duration_years} yrs | "
            f"Risk: {self.risk_appetite} | Target return: {self.target_return:.0%} | "
            f"Prefer: {pref} | Exclude: {excl}"
        )


# ---------------------------------------------------------------------------
# Natural-language query parsing
# ---------------------------------------------------------------------------
_NUM_WORDS = {"million": 1_000_000, "m": 1_000_000, "crore": 10_000_000,
              "lakh": 100_000, "lac": 100_000, "k": 1_000, "billion": 1_000_000_000}


def _parse_amount(text: str) -> float | None:
    m = re.search(r"(\d[\d,\.]*)\s*(million|billion|crore|lakh|lac|m|k)\b", text)
    if m:
        num = float(m.group(1).replace(",", ""))
        return num * _NUM_WORDS[m.group(2)]
    m = re.search(r"(?:invest|amount|rs\.?|pkr)\s*(\d[\d,]{4,})", text)
    if m:
        return float(m.group(1).replace(",", ""))
    return None


def _parse_duration(text: str) -> int | None:
    m = re.search(r"(\d+)\s*(?:year|yr)", text)
    return int(m.group(1)) if m else None


def _parse_risk(text: str) -> str | None:
    for level in RISK_LEVELS:
        if re.search(rf"\b{level}\b\s*risk|\brisk\b.*\b{level}\b|\b{level}[- ]risk", text):
            return level
    for level in RISK_LEVELS:
        if re.search(rf"\b{level}\b", text):
            return level
    return None


def _parse_return(text: str) -> float | None:
    m = re.search(r"(?:return|profit|yield)[^\d]{0,20}(\d{1,3})\s*%", text)
    if not m:
        m = re.search(r"(\d{1,3})\s*%[^\d]{0,12}(?:return|profit)", text)
    return int(m.group(1)) / 100 if m else None


def parse_query(text: str, sectors: list[str],
                base: InvestorProfile | None = None) -> InvestorProfile:
    """Update an InvestorProfile from a natural-language query.

    `sectors` is the list of known sector names (for prefer/avoid matching).
    """
    p = base or InvestorProfile()
    t = text.lower()

    if (amt := _parse_amount(t)) is not None:
        p.amount = amt
    if (dur := _parse_duration(t)) is not None:
        p.duration_years = dur
    if (risk := _parse_risk(t)) is not None:
        p.risk_appetite = risk
    if (ret := _parse_return(t)) is not None:
        p.target_return = ret

    # Sector preferences: "avoid/exclude/no <sector>" vs "prefer/like <sector>"
    for sector in sectors:
        s = sector.lower()
        # match on first word of the sector name too (e.g. "technology", "banking")
        key = s.split()[0]
        if re.search(rf"(avoid|exclude|no|without|not)\b[^.]*\b{key}", t):
            if sector not in p.excluded_sectors:
                p.excluded_sectors.append(sector)
        elif re.search(rf"(prefer|like|want|favou?r|focus|stable)\b[^.]*\b{key}", t):
            if sector not in p.preferred_sectors:
                p.preferred_sectors.append(sector)

    if "diversif" in t:
        p.max_weight_per_stock = min(p.max_weight_per_stock, 0.25)
        p.min_holdings = max(p.min_holdings, 5)
    if "dividend" in t:
        if "Dividend" not in p.preferred_sectors:
            p.preferred_sectors.append("__dividend__")  # flag handled in scoring

    return p
