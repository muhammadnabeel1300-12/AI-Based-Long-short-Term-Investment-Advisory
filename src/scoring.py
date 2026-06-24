"""AI Recommendation Engine — heuristic stock scoring (brief section 4.3).

Each stock is scored 0-100 by a weighted heuristic combining the five factors
from the brief. Raw features are min-max normalised across the knowledge base
so the weights (30/20/15/20/15) act on comparable [0,1] scales. The investor
profile tilts the score (sector preferences, dividend focus, risk appetite).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config
from .investor_profile import InvestorProfile

W = config.HEURISTIC_WEIGHTS


def _minmax(s: pd.Series) -> pd.Series:
    lo, hi = s.min(), s.max()
    if hi - lo < 1e-12:
        return pd.Series(0.5, index=s.index)
    return (s - lo) / (hi - lo)


def score_stocks(kb: pd.DataFrame, profile: InvestorProfile) -> pd.DataFrame:
    """Return the knowledge base with heuristic factor columns + total score.

    Excluded sectors are dropped. The remaining stocks receive a transparent
    additive score so the explainability module can cite each contribution.
    """
    df = kb.copy()

    # --- Hard constraint: drop excluded sectors ---
    df = df[~df["sector"].isin(profile.excluded_sectors)].reset_index(drop=True)
    if df.empty:
        return df

    dividend_focus = "__dividend__" in profile.preferred_sectors
    pref_sectors = [s for s in profile.preferred_sectors if s != "__dividend__"]

    # --- Normalised factor bases ([0,1], higher = better) ---
    growth_n = _minmax(df["avg_annual_growth"])
    lowvol_n = 1 - _minmax(df["volatility"])           # lower vol -> higher
    div_n = _minmax(df["dividend_yield"])
    mom_n = _minmax(df["momentum_1y"])

    # Sector diversification factor: reward membership in preferred sectors and
    # reward rarer sectors (fewer peers => more diversifying benefit).
    sector_counts = df["sector"].map(df["sector"].value_counts())
    rarity_n = 1 - _minmax(sector_counts.astype(float))
    pref_bonus = df["sector"].isin(pref_sectors).astype(float)
    sector_n = np.clip(0.5 * rarity_n + 0.5 * pref_bonus, 0, 1) if pref_sectors \
        else rarity_n

    # --- Weighted contributions ---
    df["f_growth"] = W["long_term_growth"] * growth_n
    df["f_lowvol"] = W["low_volatility"] * lowvol_n
    df["f_dividend"] = W["dividend_stability"] * div_n * (1.5 if dividend_focus else 1.0)
    df["f_sector"] = W["sector_diversification"] * sector_n
    df["f_momentum"] = W["momentum_trend"] * mom_n

    df["heuristic_score"] = (
        df["f_growth"] + df["f_lowvol"] + df["f_dividend"]
        + df["f_sector"] + df["f_momentum"]
    )

    # --- Risk-appetite tilt -------------------------------------------------
    # Low-risk investors penalise high risk scores; high-risk investors tolerate
    # them in exchange for growth. Tilt is a small +-15% adjustment.
    risk_n = _minmax(df["risk_score"])
    if profile.risk_appetite == "low":
        df["heuristic_score"] *= (1 - 0.15 * risk_n)
    elif profile.risk_appetite == "high":
        df["heuristic_score"] *= (1 + 0.10 * growth_n - 0.05 * (1 - risk_n))

    df["heuristic_score"] = df["heuristic_score"].round(2)
    return df.sort_values("heuristic_score", ascending=False).reset_index(drop=True)


def factor_breakdown(row: pd.Series) -> dict[str, float]:
    """Return the per-factor point contributions for one scored stock."""
    return {
        "Long-Term Growth": round(float(row["f_growth"]), 1),
        "Low Volatility": round(float(row["f_lowvol"]), 1),
        "Dividend Stability": round(float(row["f_dividend"]), 1),
        "Sector Diversification": round(float(row["f_sector"]), 1),
        "Momentum Trend": round(float(row["f_momentum"]), 1),
    }
