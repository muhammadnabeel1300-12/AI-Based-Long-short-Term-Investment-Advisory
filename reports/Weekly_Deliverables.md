# Weekly Deliverables & Evaluation Mapping

This document maps the implemented system to the four weekly milestones in the
project brief (section 9). All deliverables are covered in one integrated MVP.

---

## Week 1 — Problem Modeling & Data Preparation (20%)

**Deliverables**

- **Finalized problem definition** — Long-term portfolio allocation modelled as
  an AI optimization problem: choose weights `w` (on the simplex) over 15 PSX
  stocks to maximize a utility blending return, risk, heuristic quality and
  diversification, subject to investor constraints. (`src/portfolio.py`)
- **Dataset collection** — 15 well-known PSX companies across 9 sectors, last
  5 years (Nov 2017 – Nov 2022). Cleaned + sliced in `src/data_prep.py` →
  `data/processed/*.csv`.
- **Stock features identified** — avg annual growth (CAGR), expected annual
  return, volatility, max drawdown, 1-year momentum, dividend yield, stability
  score, risk score. Built in `src/features.py` → `data/knowledge_base.csv`.
- **Initial UI mockup** — implemented directly as the Streamlit sidebar +
  5-tab layout (`app.py`).
- **Heuristic design draft** — see Week 2 / `src/scoring.py`.

**Evaluation criteria met:** clear MILP-style modeling, clean reproducible
dataset pipeline, feasible design implemented end-to-end.

---

## Week 2 — AI Recommendation Engine (25%)

**Deliverables**

- **Stock scoring system** — weighted heuristic (30/20/15/20/15) over
  normalised factors in `src/scoring.py`; per-factor contributions retained for
  explainability.
- **Investor profile module** — `src/investor_profile.py` with a
  natural-language query parser (amount, duration, risk, target return,
  prefer/avoid sectors, dividend focus, diversification intent).
- **Initial recommendation logic** — ranked candidate stocks after applying
  hard sector exclusions and risk-appetite tilts.
- **Basic visualization** — heuristic-score bar chart + knowledge-base table in
  the dashboard.

**Evaluation criteria met:** transparent heuristics, reasoning surfaced
per factor, explainable ranking.

---

## Week 3 — Optimization Algorithms (30%)

**Deliverables**

- **Hill Climbing** — steepest-ascent local search with random restarts
  (`optimization.hill_climbing`).
- **Simulated Annealing** — geometric cooling schedule, probabilistic
  acceptance of worsening moves (`optimization.simulated_annealing`).
- **Portfolio optimization results** — both run on the same `PortfolioProblem`;
  metrics: expected return, volatility, Sharpe, diversification, holdings.
- **Comparison experiments** — `optimization.compare` + side-by-side metrics and
  convergence curves in the **Optimization** tab.

**Evaluation criteria met:** correct simplex-constrained search, explicit
HC-vs-SA comparison, constraint handling via penalty function
(`portfolio.penalty`: max weight per stock, min holdings, volatility cap,
single-sector cap).

**Typical experimental finding:** Simulated Annealing reaches a higher-utility
portfolio than Hill Climbing because HC halts at the first local optimum of each
restart, while SA's early high-temperature acceptance escapes local optima
before cooling.

---

## Week 4 — Final Integration & Demonstration (25%)

**Deliverables**

- **Complete working MVP** — `streamlit run app.py` ties profile → scoring →
  optimization → explanation → visualization.
- **Final report** — this document + `README.md`.
- **Optimization comparison report** — Week 3 section + in-app convergence/metrics.
- **Visualizations (4.6):** portfolio allocation pie, sector distribution pie,
  risk-vs-return scatter (with portfolio star), projected growth band, and the
  HC-vs-SA convergence chart.
- **Explainability (4.5):** `explain.explain_portfolio` produces a portfolio
  narrative + per-stock reasoning citing the dominant heuristic factors.

**Evaluation criteria met:** full integration, AI concepts demonstrated,
quality visualizations, explainable output.

---

## Oral examination readiness (section 10)

- **Why this portfolio?** — Explainability tab cites each stock's top factors.
- **Why is SA useful here?** — escapes local optima; see convergence curves.
- **Why can Hill Climbing get stuck?** — greedy ascent halts at first local
  optimum; mitigated only partially by restarts.
- **How is risk modelled?** — annualised volatility from the covariance matrix +
  max drawdown; risk-aversion λ from risk appetite.
- **Constraints?** — `portfolio.penalty` (budget=Σw=1, max weight, min holdings,
  volatility cap, sector cap) and hard sector exclusions.
- **How does scoring work?** — weighted normalised heuristic, see `scoring.py`.
