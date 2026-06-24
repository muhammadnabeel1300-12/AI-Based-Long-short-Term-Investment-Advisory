"""Interface & Visualization Dashboard (brief sections 4.1, 4.6).

Streamlit app tying together the investor profile, recommendation engine,
portfolio optimisers (Hill Climbing vs Simulated Annealing), explainability
and all required visualisations.

Run:  ``streamlit run app.py``
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import config, ui
from src.explain import explain_portfolio
from src.features import build_knowledge_base, load_knowledge_base
from src.investor_profile import InvestorProfile, parse_query
from src.optimization import compare
from src.portfolio import PortfolioProblem
from src.scoring import score_stocks

st.set_page_config(page_title="Helios · AI Investment Advisor", page_icon="📈",
                   layout="wide", initial_sidebar_state="expanded")
ui.inject_css()


# ---------------------------------------------------------------------------
# Data loading (cached)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def get_kb() -> pd.DataFrame:
    if not os.path.exists(config.KB_PATH):
        return build_knowledge_base(verbose=False)
    return load_knowledge_base()


@st.cache_data(show_spinner="Optimising portfolio…")
def run_optimization(profile_dict: dict, _kb: pd.DataFrame):
    profile = InvestorProfile(**profile_dict)
    scored = score_stocks(_kb, profile)
    problem = PortfolioProblem.from_scored(scored, profile)
    results = compare(problem, seed=42)
    return scored, problem, results


kb = get_kb()
SECTORS = sorted(kb["sector"].unique())


# ---------------------------------------------------------------------------
# Sidebar — Investor Profile (4.1)
# ---------------------------------------------------------------------------
st.sidebar.markdown(
    "<div style='font-family:Plus Jakarta Sans;font-weight:800;font-size:1.35rem;"
    "background:linear-gradient(90deg,#34d399,#22d3ee);-webkit-background-clip:text;"
    "background-clip:text;-webkit-text-fill-color:transparent;'>◆ HELIOS</div>"
    "<div style='color:#8ca0bd;font-size:.82rem;margin:2px 0 14px;'>Investor Profile Studio</div>",
    unsafe_allow_html=True,
)
st.sidebar.caption("Type a query in plain English, or fine-tune the controls.")

query = st.sidebar.text_area(
    "Natural-language query",
    placeholder='e.g. "Invest 5 million PKR for 5 years with medium risk, '
                'return above 30%, prefer banking, avoid technology"',
    height=90,
)

parsed = parse_query(query, SECTORS) if query.strip() else InvestorProfile()

amount = st.sidebar.number_input("Investment amount (PKR)", 100_000, 10_000_000_000,
                                 int(parsed.amount), step=100_000)
duration = st.sidebar.slider("Duration (years)", 1, 20, int(parsed.duration_years))
risk = st.sidebar.select_slider("Risk appetite", ["low", "medium", "high"],
                                value=parsed.risk_appetite)
target = st.sidebar.slider("Target annual return (%)", 0, 100,
                           int(parsed.target_return * 100)) / 100
preferred = st.sidebar.multiselect("Preferred sectors", SECTORS,
                                   [s for s in parsed.preferred_sectors if s in SECTORS])
excluded = st.sidebar.multiselect("Excluded sectors", SECTORS,
                                  [s for s in parsed.excluded_sectors if s in SECTORS])
max_w = st.sidebar.slider("Max weight per stock (%)", 10, 100,
                          int(parsed.max_weight_per_stock * 100)) / 100
min_h = st.sidebar.slider("Minimum holdings", 1, 10, int(parsed.min_holdings))

profile_dict = dict(
    amount=float(amount), duration_years=int(duration), risk_appetite=risk,
    target_return=float(target),
    preferred_sectors=preferred + (["__dividend__"] if "dividend" in query.lower() else []),
    excluded_sectors=excluded, max_weight_per_stock=float(max_w), min_holdings=int(min_h),
)
profile = InvestorProfile(**profile_dict)

run = st.sidebar.button("🚀 Build Portfolio", type="primary", width="stretch")

st.sidebar.divider()
if st.sidebar.button("🔄 Rebuild knowledge base", width="stretch"):
    get_kb.clear()
    build_knowledge_base(verbose=False)
    st.sidebar.success("Knowledge base rebuilt.")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
ui.hero(
    "AI-Based Long-Term Investment Advisory",
    "An explainable decision-support engine that scores Pakistan Stock Exchange "
    "blue-chips with AI heuristics, then optimises your portfolio using Hill "
    "Climbing and Simulated Annealing — tailored to your goals, risk appetite "
    "and target return.",
    ["🏛️ 15 PSX Companies", "📅 5-Year History (2017–2022)", "🧭 9 Sectors",
     "⚙️ Hill Climbing + Simulated Annealing", "🧠 Explainable AI"],
)

# ---------------------------------------------------------------------------
# Run pipeline BEFORE layout so the KPI strip can sit above the tabs.
# ---------------------------------------------------------------------------
if run:
    scored = score_stocks(kb, profile)
    if scored.empty:
        st.error("⚠️ All stocks were excluded by your sector filters. "
                 "Relax the **Excluded sectors** constraint and try again.")
        st.stop()
    scored, problem, results = run_optimization(profile_dict, kb)
    best = max(results.values(), key=lambda r: r.score)
    best_w = best.weights
    bm = best.metrics
    _ret_trend = "up" if bm["expected_return"] >= profile.target_return else "down"
    ui.kpi_row([
        {"label": "Expected return", "value": f"{bm['expected_return']:.1%}",
         "sub": ("meets" if _ret_trend == "up" else "below") + f" {profile.target_return:.0%} target",
         "trend": _ret_trend},
        {"label": "Volatility", "value": f"{bm['volatility']:.1%}",
         "sub": f"cap {profile.max_portfolio_volatility:.0%} ({profile.risk_appetite})", "trend": "neutral"},
        {"label": "Sharpe ratio", "value": f"{bm['sharpe']:.2f}",
         "sub": "risk-adjusted return", "trend": "up" if bm["sharpe"] > 0 else "down"},
        {"label": "Strategy", "value": "SA" if best.method.startswith("Sim") else "HC",
         "sub": f"{bm['n_holdings']} holdings · div {bm['diversification']:.2f}", "trend": "up"},
    ])
else:
    ui.kpi_row([
        {"label": "Companies", "value": f"{len(kb)}", "sub": "PSX blue-chips", "trend": "neutral"},
        {"label": "Sectors", "value": f"{len(SECTORS)}", "sub": "diversified universe", "trend": "neutral"},
        {"label": "History", "value": f"{config.ANALYSIS_YEARS} yrs", "sub": "daily price data", "trend": "neutral"},
        {"label": "Avg dividend", "value": f"{kb['dividend_yield'].mean():.1%}", "sub": "across universe", "trend": "up"},
    ])

tab_kb, tab_rec, tab_opt, tab_viz, tab_explain = st.tabs(
    ["🗃️ Knowledge Base", "⭐ Recommendations", "⚙️ Optimization",
     "📊 Visualizations", "🧠 Explainability"])

# ---- Knowledge Base tab (always available) ---------------------------------
with tab_kb:
    ui.section("Stock Knowledge Base",
               "Features extracted from last-5-year price history per company.")
    show = kb[["ticker", "company", "sector", "avg_annual_growth", "exp_annual_return",
               "volatility", "max_drawdown", "momentum_1y", "dividend_yield",
               "stability_score", "risk_score"]]
    st.dataframe(
        show.style.format({
            "avg_annual_growth": "{:.1%}", "exp_annual_return": "{:.1%}",
            "volatility": "{:.1%}", "max_drawdown": "{:.1%}", "momentum_1y": "{:.1%}",
            "dividend_yield": "{:.1%}",
        }).background_gradient(subset=["stability_score"], cmap="Greens")
          .background_gradient(subset=["risk_score"], cmap="Reds"),
        width="stretch", height=560,
    )

if not run:
    with tab_rec:
        st.info("👈 Set your profile in the sidebar and click **Build Portfolio** "
                "to generate scored recommendations, an optimised allocation and "
                "a full explainability report.")
    st.stop()

# ---- Recommendations tab ---------------------------------------------------
with tab_rec:
    ui.section("Heuristic Stock Scores", f"Profile → {profile.summary()}")
    factor_cols = ["f_growth", "f_lowvol", "f_dividend", "f_sector", "f_momentum"]
    disp = scored[["ticker", "sector", "heuristic_score"] + factor_cols].copy()
    disp.columns = ["Ticker", "Sector", "Score", "Growth", "LowVol",
                    "Dividend", "Diversify", "Momentum"]
    st.dataframe(
        disp.style.format({c: "{:.1f}" for c in disp.columns[2:]})
            .background_gradient(subset=["Score"], cmap="Blues"),
        width="stretch", height=520)
    fig = px.bar(scored.sort_values("heuristic_score"), x="heuristic_score", y="ticker",
                 color="sector", orientation="h", title="Heuristic score by stock")
    st.plotly_chart(ui.plotly_theme(fig), width="stretch")

# ---- Optimization tab ------------------------------------------------------
with tab_opt:
    ui.section("Hill Climbing vs Simulated Annealing",
               "Two local-search optimisers run on the same constrained problem.")
    cols = st.columns(2)
    rows = []
    for i, r in enumerate(results.values()):
        m = r.metrics
        with cols[i]:
            st.markdown(f"### {r.method}")
            st.metric("Objective (utility)", f"{r.score:.4f}")
            c1, c2 = st.columns(2)
            c1.metric("Expected return", f"{m['expected_return']:.1%}")
            c2.metric("Volatility", f"{m['volatility']:.1%}")
            c1.metric("Sharpe", f"{m['sharpe']:.2f}")
            c2.metric("Holdings", m["n_holdings"])
        rows.append({"Method": r.method, "Objective": r.score,
                     "Expected return": m["expected_return"], "Volatility": m["volatility"],
                     "Sharpe": m["sharpe"], "Diversification": m["diversification"],
                     "Holdings": m["n_holdings"], "Iterations": r.iterations})
    winner = "🏆 **Simulated Annealing**" if best.method.startswith("Sim") else "🏆 **Hill Climbing**"
    st.success(f"{winner} produced the higher-utility portfolio "
               f"({best.score:.4f}). SA can escape local optima where hill climbing "
               f"gets stuck — see convergence curves below.")
    st.dataframe(pd.DataFrame(rows).style.format({
        "Objective": "{:.4f}", "Expected return": "{:.1%}", "Volatility": "{:.1%}",
        "Sharpe": "{:.2f}", "Diversification": "{:.2f}"}), width="stretch")

    conv = go.Figure()
    for r in results.values():
        conv.add_trace(go.Scatter(y=r.history, mode="lines", name=r.method))
    conv.update_layout(title="Convergence: best objective vs iteration",
                       xaxis_title="iteration", yaxis_title="best objective")
    st.plotly_chart(ui.plotly_theme(conv), width="stretch")

# ---- Visualizations tab ----------------------------------------------------
with tab_viz:
    ui.section("Portfolio Visualizations",
               "Allocation, sector mix, risk-return positioning and projected growth.")
    mask = best_w > 0.01
    alloc = pd.DataFrame({
        "ticker": np.array(problem.tickers)[mask],
        "sector": np.array(problem.sectors)[mask],
        "weight": best_w[mask],
        "amount": best_w[mask] * profile.amount,
    })
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(ui.plotly_theme(px.pie(alloc, names="ticker", values="weight", hole=0.55,
                               title="Portfolio allocation")), width="stretch")
    with c2:
        sec = alloc.groupby("sector", as_index=False)["weight"].sum()
        st.plotly_chart(ui.plotly_theme(px.pie(sec, names="sector", values="weight", hole=0.55,
                               title="Sector distribution")), width="stretch")

    # Risk vs return scatter for all candidates + portfolio point.
    rr = scored.copy()
    rr["weight"] = best_w
    fig_rr = px.scatter(rr, x="volatility", y="exp_annual_return", size="heuristic_score",
                        color="sector", text="ticker", title="Risk vs Return (per stock)")
    fig_rr.add_trace(go.Scatter(
        x=[problem.volatility(best_w)], y=[problem.expected_return(best_w)],
        mode="markers+text", text=["PORTFOLIO"], textposition="top center",
        marker=dict(size=22, symbol="star", color="#34d399",
                    line=dict(width=2, color="#04261b")), name="Portfolio"))
    fig_rr.update_traces(textposition="top center", selector=dict(mode="markers+text"))
    st.plotly_chart(ui.plotly_theme(fig_rr), width="stretch")

    # Projected growth over the investment horizon (compounded expected return).
    er = problem.expected_return(best_w)
    vol = problem.volatility(best_w)
    yrs = np.arange(0, profile.duration_years + 1)
    base = profile.amount * (1 + er) ** yrs
    up = profile.amount * (1 + er + vol) ** yrs
    dn = profile.amount * (1 + max(er - vol, -0.95)) ** yrs
    grow = go.Figure()
    grow.add_trace(go.Scatter(x=yrs, y=up, name="optimistic (+1σ)", line=dict(dash="dot")))
    grow.add_trace(go.Scatter(x=yrs, y=base, name="expected", line=dict(width=3)))
    grow.add_trace(go.Scatter(x=yrs, y=dn, name="pessimistic (−1σ)", line=dict(dash="dot"),
                              fill="tonexty"))
    grow.update_layout(title=f"Projected growth of {profile.amount:,.0f} PKR over "
                             f"{profile.duration_years} years",
                       xaxis_title="year", yaxis_title="value (PKR)")
    st.plotly_chart(ui.plotly_theme(grow), width="stretch")
    st.caption("Projection compounds the optimised expected return; the band reflects "
               "±1 annual volatility. Illustrative only — not a guarantee.")

# ---- Explainability tab ----------------------------------------------------
with tab_explain:
    ui.section("Why this portfolio?", "Transparent, factor-level reasoning behind every pick.")
    ex = explain_portfolio(problem, best_w, scored, profile, best.method)
    st.info(ex["summary"])
    st.markdown("#### Per-stock reasoning")
    for line in ex["stock_explanations"]:
        st.markdown(f"- {line}")
    st.markdown("#### Allocation table")
    mask = best_w > 0.01
    tbl = pd.DataFrame({
        "Ticker": np.array(problem.tickers)[mask],
        "Sector": np.array(problem.sectors)[mask],
        "Weight": best_w[mask],
        "Amount (PKR)": best_w[mask] * profile.amount,
    }).sort_values("Weight", ascending=False)
    st.dataframe(tbl.style.format({"Weight": "{:.1%}", "Amount (PKR)": "{:,.0f}"}),
                 width="stretch")
