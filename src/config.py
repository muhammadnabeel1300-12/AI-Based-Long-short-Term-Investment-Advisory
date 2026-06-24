"""Central configuration for the AI-Based Long-Term Investment Advisory System.

Defines the 15 selected PSX companies (sector + assumed long-term average
dividend yield), data paths, the analysis window (last 5 years), the
risk-free rate and the heuristic factor weights from the project brief.
"""
from __future__ import annotations

import os

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Source dataset (Pakistan Stock Exchange historical CSVs supplied by the user).
RAW_DATA_DIR = r"c:\Users\hp\Downloads\archive (1)"

# Where this project stores cleaned / derived artefacts.
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
KB_PATH = os.path.join(DATA_DIR, "knowledge_base.csv")

# ---------------------------------------------------------------------------
# Analysis window
# ---------------------------------------------------------------------------
# The dataset ends in Nov 2022, so "last 5 years" => 2017-11 .. 2022-11.
ANALYSIS_YEARS = 5
TRADING_DAYS_PER_YEAR = 252

# Pakistan risk-free proxy (approx. avg T-bill yield over the window) used for
# the Sharpe-style risk-adjusted utility. Expressed as an annual decimal.
RISK_FREE_RATE = 0.10

# ---------------------------------------------------------------------------
# Selected companies
# ---------------------------------------------------------------------------
# 15 well-known PSX blue-chips spanning 9 sectors for genuine diversification.
# `div_yield` is an assumed long-term average annual dividend yield (decimal).
# The price CSVs contain only OHLCV data (no payout history), so these values
# are curated sector-typical estimates and are documented as an external input
# to the knowledge base (see README, "Data limitations").
COMPANIES: dict[str, dict] = {
    "Lucky Cement Limited":              {"ticker": "LUCK", "sector": "Cement",            "div_yield": 0.018},
    "D.G. Khan Cement Company Limited":  {"ticker": "DGKC", "sector": "Cement",            "div_yield": 0.025},
    "MCB Bank Limited":                  {"ticker": "MCB",  "sector": "Banking",           "div_yield": 0.085},
    "Habib Bank Limited":                {"ticker": "HBL",  "sector": "Banking",           "div_yield": 0.060},
    "Meezan Bank Limited":               {"ticker": "MEBL", "sector": "Banking",           "div_yield": 0.055},
    "Engro Corporation Limited":         {"ticker": "ENGRO","sector": "Chemical",          "div_yield": 0.070},
    "Fauji Fertilizer Company Limited":  {"ticker": "FFC",  "sector": "Fertilizer",        "div_yield": 0.110},
    "Pakistan State Oil Company Limited":{"ticker": "PSO",  "sector": "Oil & Gas Mktg",    "div_yield": 0.045},
    "Pakistan Petroleum Limited":        {"ticker": "PPL",  "sector": "Oil & Gas Exp",     "div_yield": 0.050},
    "Mari Petroleum Company Limited":    {"ticker": "MARI", "sector": "Oil & Gas Exp",     "div_yield": 0.030},
    "The Hub Power Company Limited":     {"ticker": "HUBC", "sector": "Power",             "div_yield": 0.090},
    "Nestle Pakistan Limited":           {"ticker": "NESTLE","sector": "Food & Personal",  "div_yield": 0.030},
    "Nishat Mills Limited":              {"ticker": "NML",  "sector": "Textile",           "div_yield": 0.055},
    "Systems Limited":                   {"ticker": "SYS",  "sector": "Technology",        "div_yield": 0.008},
    "Indus Motor Company Limited":       {"ticker": "INDU", "sector": "Automobile",        "div_yield": 0.065},
}

# ---------------------------------------------------------------------------
# Heuristic factor weights (from project brief section 4.3)
# ---------------------------------------------------------------------------
HEURISTIC_WEIGHTS = {
    "long_term_growth": 30,
    "low_volatility":   20,
    "dividend_stability": 15,
    "sector_diversification": 20,
    "momentum_trend":   15,
}
