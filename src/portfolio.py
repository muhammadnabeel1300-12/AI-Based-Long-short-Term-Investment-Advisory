"""Portfolio model: utility function, constraints (CSP) & evaluation.

Defines the optimisation problem the search algorithms operate on. A solution
is a weight vector ``w`` over the candidate stocks with ``w >= 0`` and
``sum(w) = 1``. The objective blends risk-adjusted return, heuristic quality
and diversification, with penalties for violating investor constraints.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import config
from .data_prep import load_processed
from .investor_profile import InvestorProfile


def build_return_matrix(companies: list[str]) -> pd.DataFrame:
    """Aligned daily-return matrix (columns = tickers) for covariance."""
    series = {}
    for company in companies:
        df = load_processed(company).set_index("Date")["Close"]
        series[config.COMPANIES[company]["ticker"]] = df.pct_change()
    mat = pd.DataFrame(series).dropna()
    return mat


@dataclass
class PortfolioProblem:
    """Holds everything the optimisers need to score a weight vector."""
    tickers: list[str]
    exp_returns: np.ndarray        # annualised expected return per stock
    cov: np.ndarray                # annualised covariance matrix
    heuristic: np.ndarray          # 0-100 heuristic score per stock
    sectors: list[str]
    profile: InvestorProfile

    # ------------------------------------------------------------------
    @classmethod
    def from_scored(cls, scored: pd.DataFrame, profile: InvestorProfile) -> "PortfolioProblem":
        companies = scored["company"].tolist()
        ret_mat = build_return_matrix(companies)
        tickers = scored["ticker"].tolist()
        ret_mat = ret_mat[tickers]                      # align column order
        cov = ret_mat.cov().values * config.TRADING_DAYS_PER_YEAR
        exp = scored["exp_annual_return"].values.astype(float)
        return cls(
            tickers=tickers,
            exp_returns=exp,
            cov=cov,
            heuristic=scored["heuristic_score"].values.astype(float),
            sectors=scored["sector"].tolist(),
            profile=profile,
        )

    @property
    def n(self) -> int:
        return len(self.tickers)

    # ------------------------------------------------------------------
    # Core portfolio metrics
    # ------------------------------------------------------------------
    def expected_return(self, w: np.ndarray) -> float:
        return float(w @ self.exp_returns)

    def volatility(self, w: np.ndarray) -> float:
        return float(np.sqrt(max(w @ self.cov @ w, 0.0)))

    def sharpe(self, w: np.ndarray) -> float:
        vol = self.volatility(w)
        if vol < 1e-9:
            return 0.0
        return (self.expected_return(w) - config.RISK_FREE_RATE) / vol

    def diversification(self, w: np.ndarray) -> float:
        """1 - Herfindahl index over stocks (0 = concentrated, ->1 spread)."""
        return float(1 - np.sum(w ** 2))

    def n_holdings(self, w: np.ndarray, thresh: float = 0.01) -> int:
        return int(np.sum(w > thresh))

    def sector_weights(self, w: np.ndarray) -> dict[str, float]:
        out: dict[str, float] = {}
        for wi, sec in zip(w, self.sectors):
            out[sec] = out.get(sec, 0.0) + float(wi)
        return out

    def metrics(self, w: np.ndarray) -> dict:
        return {
            "expected_return": self.expected_return(w),
            "volatility": self.volatility(w),
            "sharpe": self.sharpe(w),
            "diversification": self.diversification(w),
            "n_holdings": self.n_holdings(w),
            "avg_heuristic": float(w @ self.heuristic),
        }

    # ------------------------------------------------------------------
    # Constraint penalties (CSP / soft constraints)
    # ------------------------------------------------------------------
    def penalty(self, w: np.ndarray) -> float:
        p = self.profile
        pen = 0.0
        # Max weight per stock.
        over = np.clip(w - p.max_weight_per_stock, 0, None)
        pen += 5.0 * float(np.sum(over))
        # Minimum number of holdings.
        short = max(0, p.min_holdings - self.n_holdings(w))
        pen += 0.10 * short
        # Volatility cap (risk appetite).
        vol_excess = max(0.0, self.volatility(w) - p.max_portfolio_volatility)
        pen += 3.0 * vol_excess
        # Single-sector concentration cap (<= 50%).
        max_sector = max(self.sector_weights(w).values())
        pen += 2.0 * max(0.0, max_sector - 0.50)
        return pen

    # ------------------------------------------------------------------
    # Objective (utility) — higher is better
    # ------------------------------------------------------------------
    def objective(self, w: np.ndarray) -> float:
        p = self.profile
        ret = self.expected_return(w)
        var = float(w @ self.cov @ w)
        # Mean-variance utility with risk-aversion from the profile.
        utility = ret - p.risk_aversion * var
        # Heuristic quality (scaled 0-100 -> ~0-1).
        utility += 0.30 * (w @ self.heuristic) / 100.0
        # Diversification reward.
        utility += 0.20 * self.diversification(w)
        # Reward meeting the target return; penalise shortfall.
        utility += 0.50 * (ret - p.target_return)
        # Constraint penalties.
        utility -= self.penalty(w)
        return float(utility)
