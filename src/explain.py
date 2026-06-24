"""Explainability Module (brief section 4.5).

Generates human-readable reasoning for why each stock was selected and why the
overall portfolio fits the investor profile, citing the heuristic factor
contributions and risk-return characteristics.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .investor_profile import InvestorProfile
from .portfolio import PortfolioProblem
from .scoring import factor_breakdown


def explain_stock(row: pd.Series, weight: float) -> str:
    """One-stock explanation citing its strongest heuristic factors."""
    factors = factor_breakdown(row)
    top = sorted(factors.items(), key=lambda kv: kv[1], reverse=True)[:3]
    reasons = []
    for name, pts in top:
        if pts <= 0.1:
            continue
        reasons.append(f"{name.lower()} (+{pts} pts)")

    extras = []
    if row["dividend_yield"] >= 0.06:
        extras.append(f"attractive ~{row['dividend_yield']:.1%} dividend yield")
    if row["volatility"] <= 0.27:
        extras.append("relatively low volatility")
    if row["avg_annual_growth"] > 0.05:
        extras.append(f"strong {row['avg_annual_growth']:.1%} annualised growth")
    if row["stability_score"] >= 45:
        extras.append("high historical stability")

    why = "; ".join(reasons) if reasons else "balanced overall profile"
    extra_txt = (" It also offers " + ", ".join(extras) + ".") if extras else ""
    return (f"{row['ticker']} ({row['sector']}) — allocated {weight:.1%}. "
            f"Selected mainly for {why}.{extra_txt}")


def explain_portfolio(problem: PortfolioProblem, weights: np.ndarray,
                      scored: pd.DataFrame, profile: InvestorProfile,
                      method: str) -> dict:
    """Build a structured explanation for the optimised portfolio."""
    m = problem.metrics(weights)
    order = np.argsort(weights)[::-1]

    stock_lines = []
    for idx in order:
        if weights[idx] <= 0.01:
            continue
        row = scored.iloc[idx]
        stock_lines.append(explain_stock(row, float(weights[idx])))

    sector_w = {k: v for k, v in sorted(problem.sector_weights(weights).items(),
                                        key=lambda kv: kv[1], reverse=True)
                if v > 0.01}

    # Portfolio-level narrative.
    target_txt = ("meets" if m["expected_return"] >= profile.target_return
                  else "falls short of")
    summary = (
        f"Using {method}, the system built a {m['n_holdings']}-stock portfolio with an "
        f"expected annual return of {m['expected_return']:.1%} and annual volatility of "
        f"{m['volatility']:.1%} (Sharpe {m['sharpe']:.2f}). This {target_txt} your "
        f"{profile.target_return:.0%} target return while respecting your "
        f"{profile.risk_appetite}-risk appetite (volatility cap "
        f"{profile.max_portfolio_volatility:.0%}). Diversification index is "
        f"{m['diversification']:.2f} across {len(sector_w)} sectors, with no single "
        f"position above {weights.max():.1%}."
    )

    return {
        "summary": summary,
        "stock_explanations": stock_lines,
        "sector_weights": sector_w,
        "metrics": m,
    }
