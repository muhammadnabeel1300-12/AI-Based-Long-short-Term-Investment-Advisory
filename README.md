# AI-Based Long-Term Investment Advisory & Portfolio Optimization System

An intelligent **decision-support** platform that recommends and optimizes a
long-term stock portfolio for an investor, based on their amount, duration,
risk appetite, target return and sector preferences. It uses classic AI
techniques — **heuristic evaluation, local search (Hill Climbing),
Simulated Annealing, constraint handling and explainable recommendations** —
not real-time trading or deep learning.

> Built on the **Pakistan Stock Exchange (PSX)** dataset: **15 well-known
> companies**, **last 5 years** of daily price history (Nov 2017 – Nov 2022).

---

## Selected companies (9 sectors)

| Sector | Companies |
|---|---|
| Cement | Lucky Cement (LUCK), D.G. Khan Cement (DGKC) |
| Banking | MCB Bank (MCB), Habib Bank (HBL), Meezan Bank (MEBL) |
| Chemical | Engro Corporation (ENGRO) |
| Fertilizer | Fauji Fertilizer (FFC) |
| Oil & Gas | Pakistan State Oil (PSO), Pakistan Petroleum (PPL), Mari Petroleum (MARI) |
| Power | The Hub Power Company (HUBC) |
| Food | Nestlé Pakistan (NESTLE) |
| Textile | Nishat Mills (NML) |
| Technology | Systems Limited (SYS) |
| Automobile | Indus Motor Company (INDU) |

---

## Architecture

```
src/
  config.py            # companies, sectors, paths, heuristic weights
  data_prep.py         # load + clean + slice last 5 years  -> data/processed/
  features.py          # feature extraction -> data/knowledge_base.csv
  investor_profile.py  # profile dataclass + natural-language query parser
  scoring.py           # heuristic stock scoring engine (4.3)
  portfolio.py         # utility function, covariance, constraints/CSP
  optimization.py      # Hill Climbing + Simulated Annealing + compare
  explain.py           # explainable recommendations (4.5)
app.py                 # Streamlit dashboard (4.1 + 4.6)
reports/Weekly_Deliverables.md
```

### AI concepts mapped to the code

| AI Topic | Where |
|---|---|
| Heuristics | `scoring.score_stocks` (weighted 30/20/15/20/15 factors) |
| Local Search | `optimization.hill_climbing` (steepest-ascent + restarts) |
| Simulated Annealing | `optimization.simulated_annealing` (geometric cooling) |
| CSP / Constraints | `portfolio.PortfolioProblem.penalty` (max weight, min holdings, vol cap, sector cap) |
| Utility Functions | `portfolio.PortfolioProblem.objective` (mean-variance + heuristic + diversification) |
| Explainable AI | `explain.explain_portfolio` |

---

## Quick start

```bash
pip install -r requirements.txt

# 1) Build the knowledge base from the raw PSX CSVs (writes data/)
python -m src.features

# 2) Launch the dashboard
streamlit run app.py
```

Then set your profile in the sidebar (or type a query like
*"Invest 5 million PKR for 5 years with medium risk, return above 30%,
prefer banking, avoid technology"*) and click **Build Portfolio**.

> The raw dataset path is configured in `src/config.py` (`RAW_DATA_DIR`).
> Update it if you move the `archive (1)` folder.

---

## Heuristic scoring (section 4.3)

Each stock gets a 0–100 score from min-max-normalised factors:

| Factor | Weight | Derived from |
|---|---|---|
| Long-Term Growth | +30 | annualised CAGR |
| Low Volatility | +20 | annualised return std-dev (inverted) |
| Dividend Stability | +15 | dividend yield |
| Sector Diversification | +20 | sector rarity + preferred-sector bonus |
| Momentum Trend | +15 | trailing 1-year return |

The investor profile then **tilts** the score by risk appetite and dividend focus.

## Optimization (section 4.4)

A solution is a weight vector on the simplex (`w ≥ 0`, `Σw = 1`). The objective:

```
utility = E[return] − λ·variance               # mean-variance (λ = risk aversion)
        + 0.30·avg_heuristic/100               # heuristic quality
        + 0.20·diversification                 # 1 − Herfindahl
        + 0.50·(E[return] − target)            # target-return reward
        − penalties(constraints)               # CSP soft constraints
```

**Hill Climbing** does steepest-ascent over weight-shift neighbours with random
restarts (can get stuck in local optima). **Simulated Annealing** accepts some
worsening moves early (high temperature) to escape those optima, then cools.
The dashboard reports both and highlights the winner with convergence curves.

---

## Data limitations (honest disclosure)

- The raw CSVs contain **OHLCV only — no dividend payout history**. Dividend
  yields in `config.COMPANIES` are **curated sector-typical estimates** used as
  an external knowledge-base input. Swap in real payout data if available.
- The 2017–2022 window was a **PSX bear market**, so several stocks show
  negative annualised growth. The system reports this honestly and will note
  when a portfolio falls short of an aggressive target return — it does **not**
  fabricate returns.
- This is a **decision-support / educational** tool, **not** investment advice.
