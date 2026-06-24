"""Week 1 deliverable: dataset collection & preprocessing.

Loads the raw PSX CSVs for the 15 selected companies, cleans them, slices the
last 5 years of trading data and writes tidy per-company files into
``data/processed``.

Run directly:  ``python -m src.data_prep``
"""
from __future__ import annotations

import os

import pandas as pd

from . import config


def _load_raw(company: str) -> pd.DataFrame:
    """Load a single raw company CSV, parsing mixed date formats robustly."""
    path = os.path.join(config.RAW_DATA_DIR, f"{company}.csv")
    df = pd.read_csv(path)
    # Some files use ISO dates, others use M/D/YYYY -> let pandas infer per row.
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", format="mixed")
    df = df.dropna(subset=["Date"])
    df = df.sort_values("Date").reset_index(drop=True)
    return df


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning: numeric coercion, drop bad rows, forward-fill gaps."""
    cols = ["Open", "High", "Low", "Close", "Volume"]
    for c in cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    # Drop rows with no Close (the only field we strictly need).
    df = df.dropna(subset=["Close"])
    # Remove non-positive prices (data errors).
    df = df[df["Close"] > 0]
    df = df.drop_duplicates(subset=["Date"]).reset_index(drop=True)
    return df


def _slice_last_years(df: pd.DataFrame, years: int) -> pd.DataFrame:
    """Keep only the most recent ``years`` of data relative to the last date."""
    last = df["Date"].max()
    cutoff = last - pd.DateOffset(years=years)
    return df[df["Date"] >= cutoff].reset_index(drop=True)


def prepare_all(verbose: bool = True) -> dict[str, pd.DataFrame]:
    """Clean + slice every selected company, persist to processed dir."""
    os.makedirs(config.PROCESSED_DIR, exist_ok=True)
    out: dict[str, pd.DataFrame] = {}
    for company in config.COMPANIES:
        df = _slice_last_years(_clean(_load_raw(company)), config.ANALYSIS_YEARS)
        ticker = config.COMPANIES[company]["ticker"]
        df.to_csv(os.path.join(config.PROCESSED_DIR, f"{ticker}.csv"), index=False)
        out[company] = df
        if verbose:
            print(f"{ticker:7s} {company:38s} {df['Date'].min().date()} -> "
                  f"{df['Date'].max().date()}  ({len(df)} rows)")
    return out


def load_processed(company: str) -> pd.DataFrame:
    """Load a previously processed company file by full company name."""
    ticker = config.COMPANIES[company]["ticker"]
    path = os.path.join(config.PROCESSED_DIR, f"{ticker}.csv")
    df = pd.read_csv(path, parse_dates=["Date"])
    return df


if __name__ == "__main__":
    prepare_all()
