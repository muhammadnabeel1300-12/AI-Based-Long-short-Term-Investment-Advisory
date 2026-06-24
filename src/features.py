"""Week 1/2 deliverable: feature extraction & stock knowledge base.

Derives long-term investment features from each company's last-5-year price
series and assembles them (plus sector & dividend info) into a single
knowledge-base table.

Run directly:  ``python -m src.features``
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config
from .data_prep import load_processed, prepare_all


def _daily_returns(close: pd.Series) -> pd.Series:
    return close.pct_change().dropna()


def compute_features(company: str, df: pd.DataFrame) -> dict:
    """Compute the investment feature set for one company."""
    meta = config.COMPANIES[company]
    close = df["Close"].astype(float).reset_index(drop=True)
    rets = _daily_returns(close)
    n_days = len(close)
    years = n_days / config.TRADING_DAYS_PER_YEAR

    # --- Long-term growth: annualised CAGR over the window ---
    cagr = (close.iloc[-1] / close.iloc[0]) ** (1 / years) - 1 if years > 0 else 0.0

    # --- Expected annual return (annualised mean of daily returns) ---
    exp_annual_return = rets.mean() * config.TRADING_DAYS_PER_YEAR

    # --- Volatility: annualised standard deviation of daily returns ---
    volatility = rets.std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)

    # --- Maximum drawdown (worst peak-to-trough decline) ---
    cum = close / close.iloc[0]
    running_max = cum.cummax()
    max_drawdown = float(((cum - running_max) / running_max).min())

    # --- Momentum trend: recent 1-year return vs full-window CAGR ---
    look = min(config.TRADING_DAYS_PER_YEAR, n_days - 1)
    momentum_1y = float(close.iloc[-1] / close.iloc[-look - 1] - 1)

    # --- Stability score (0-100): inverse of volatility & drawdown severity ---
    # Lower volatility and shallower drawdowns => higher stability.
    vol_component = np.clip(1 - volatility / 0.60, 0, 1)        # 60% vol -> 0
    dd_component = np.clip(1 + max_drawdown / 0.60, 0, 1)        # -60% dd -> 0
    stability = float(100 * (0.5 * vol_component + 0.5 * dd_component))

    # --- Risk score (0-100): higher = riskier (blend vol + drawdown) ---
    risk = float(np.clip(100 * (0.6 * volatility / 0.60 +
                                0.4 * abs(max_drawdown) / 0.60), 0, 100))

    return {
        "company": company,
        "ticker": meta["ticker"],
        "sector": meta["sector"],
        "start_date": df["Date"].min().date().isoformat(),
        "end_date": df["Date"].max().date().isoformat(),
        "n_days": n_days,
        "avg_annual_growth": round(float(cagr), 4),
        "exp_annual_return": round(float(exp_annual_return), 4),
        "volatility": round(float(volatility), 4),
        "max_drawdown": round(max_drawdown, 4),
        "momentum_1y": round(momentum_1y, 4),
        "dividend_yield": meta["div_yield"],
        "stability_score": round(stability, 2),
        "risk_score": round(risk, 2),
    }


def build_knowledge_base(rebuild_processed: bool = True,
                         verbose: bool = True) -> pd.DataFrame:
    """Build (and persist) the full stock knowledge base."""
    if rebuild_processed:
        prepare_all(verbose=verbose)

    rows = []
    for company in config.COMPANIES:
        df = load_processed(company)
        rows.append(compute_features(company, df))

    kb = pd.DataFrame(rows)
    kb.to_csv(config.KB_PATH, index=False)
    if verbose:
        print(f"\nKnowledge base written to {config.KB_PATH}")
        print(kb[["ticker", "sector", "avg_annual_growth", "volatility",
                  "dividend_yield", "stability_score", "risk_score"]].to_string(index=False))
    return kb


def load_knowledge_base() -> pd.DataFrame:
    """Load the persisted knowledge base."""
    return pd.read_csv(config.KB_PATH)


if __name__ == "__main__":
    build_knowledge_base()
