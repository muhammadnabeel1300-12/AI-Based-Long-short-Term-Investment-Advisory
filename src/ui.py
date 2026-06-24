"""Front-end design system: custom CSS theme + reusable UI components.

Gives the Streamlit dashboard a premium "fintech" identity — Google fonts,
a gradient hero, glassmorphism KPI cards, styled tabs/sidebar and buttons.
"""
from __future__ import annotations

import streamlit as st

# Brand palette
NAVY = "#0a0f1f"
PANEL = "#111a30"
EMERALD = "#34d399"
TEAL = "#22d3ee"
VIOLET = "#818cf8"
TEXT = "#e6edf6"
MUTED = "#8ca0bd"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');

:root {{
  --navy: {NAVY};
  --panel: {PANEL};
  --emerald: {EMERALD};
  --teal: {TEAL};
  --violet: {VIOLET};
  --muted: {MUTED};
}}

/* ---------- Global ---------- */
html, body, [class*="css"], .stApp {{
  font-family: 'Inter', system-ui, sans-serif;
}}
.stApp {{
  background:
    radial-gradient(1200px 600px at 12% -10%, rgba(52,211,153,.10), transparent 55%),
    radial-gradient(1000px 500px at 100% 0%, rgba(129,140,248,.12), transparent 50%),
    {NAVY};
}}
h1, h2, h3, h4 {{ font-family: 'Plus Jakarta Sans', sans-serif; letter-spacing:-.02em; }}

/* Hide default chrome, tighten layout */
#MainMenu, footer {{ visibility: hidden; }}
[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1280px; }}

/* ---------- Hero ---------- */
.hero {{
  position: relative;
  border-radius: 22px;
  padding: 30px 36px;
  margin-bottom: 18px;
  background: linear-gradient(135deg, rgba(52,211,153,.16), rgba(129,140,248,.14));
  border: 1px solid rgba(255,255,255,.08);
  box-shadow: 0 20px 60px -25px rgba(0,0,0,.8), inset 0 1px 0 rgba(255,255,255,.06);
  overflow: hidden;
}}
.hero::after {{
  content:""; position:absolute; right:-60px; top:-60px; width:260px; height:260px;
  background: radial-gradient(circle, rgba(34,211,238,.35), transparent 65%); filter: blur(10px);
}}
.hero .eyebrow {{
  display:inline-flex; align-items:center; gap:8px;
  font-size:.74rem; font-weight:600; letter-spacing:.16em; text-transform:uppercase;
  color:{TEAL}; background:rgba(34,211,238,.10); border:1px solid rgba(34,211,238,.25);
  padding:6px 12px; border-radius:999px; margin-bottom:14px;
}}
.hero h1 {{
  font-size: 2.15rem; font-weight: 800; margin: 0 0 8px 0; line-height:1.12;
  background: linear-gradient(90deg,#ffffff, #b9f5dd 60%, {TEAL});
  -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent;
}}
.hero p {{ color:{MUTED}; font-size:.98rem; max-width: 760px; margin:0; }}
.hero .pills {{ margin-top:16px; display:flex; flex-wrap:wrap; gap:8px; }}
.hero .pill {{
  font-size:.78rem; color:{TEXT}; background:rgba(255,255,255,.05);
  border:1px solid rgba(255,255,255,.10); padding:6px 12px; border-radius:999px;
}}

/* ---------- KPI cards ---------- */
.kpi-grid {{ display:grid; grid-template-columns: repeat(4, 1fr); gap:14px; margin: 4px 0 8px; }}
.kpi {{
  background: linear-gradient(180deg, rgba(255,255,255,.045), rgba(255,255,255,.01));
  border:1px solid rgba(255,255,255,.08); border-radius:16px; padding:16px 18px;
  box-shadow: 0 12px 30px -20px rgba(0,0,0,.9); transition: transform .15s ease, border-color .15s;
}}
.kpi:hover {{ transform: translateY(-3px); border-color: rgba(52,211,153,.45); }}
.kpi .label {{ color:{MUTED}; font-size:.74rem; text-transform:uppercase; letter-spacing:.10em; }}
.kpi .value {{ font-family:'Plus Jakarta Sans'; font-size:1.55rem; font-weight:700; color:{TEXT}; margin-top:6px; }}
.kpi .sub {{ font-size:.78rem; margin-top:2px; }}
.kpi .up {{ color:{EMERALD}; }} .kpi .down {{ color:#fb7185; }} .kpi .neutral {{ color:{MUTED}; }}
.kpi .accent {{ height:3px; width:38px; border-radius:99px; margin-top:12px;
  background:linear-gradient(90deg,{EMERALD},{TEAL}); }}

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] {{ gap:6px; background:transparent; border-bottom:1px solid rgba(255,255,255,.07); }}
.stTabs [data-baseweb="tab"] {{
  height:44px; padding:0 18px; border-radius:12px 12px 0 0; color:{MUTED};
  font-weight:600; font-size:.92rem; background:transparent;
}}
.stTabs [aria-selected="true"] {{
  color:{TEXT} !important; background:linear-gradient(180deg, rgba(52,211,153,.16), transparent);
  border-bottom:2px solid {EMERALD};
}}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, #0c1428, #0a0f1f);
  border-right:1px solid rgba(255,255,255,.06);
}}
[data-testid="stSidebar"] .block-container {{ padding-top: 1.2rem; }}

/* ---------- Inputs & buttons ---------- */
.stButton > button {{
  border-radius:12px; font-weight:700; border:1px solid rgba(255,255,255,.10);
  transition: transform .12s ease, box-shadow .2s;
}}
.stButton > button[kind="primary"] {{
  background:linear-gradient(135deg,{EMERALD},{TEAL}); color:#04261b; border:none;
  box-shadow:0 10px 26px -10px rgba(52,211,153,.7);
}}
.stButton > button[kind="primary"]:hover {{ transform: translateY(-2px); }}

/* ---------- Native metric fallback styling ---------- */
[data-testid="stMetric"] {{
  background: rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.08);
  border-radius:14px; padding:14px 16px;
}}
[data-testid="stMetricValue"] {{ font-family:'Plus Jakarta Sans'; font-weight:700; }}

/* ---------- DataFrames & alerts ---------- */
[data-testid="stDataFrame"] {{ border-radius:14px; overflow:hidden; border:1px solid rgba(255,255,255,.07); }}
[data-testid="stExpander"], .stAlert {{ border-radius:14px; }}

/* Section heading helper */
.section-title {{ font-family:'Plus Jakarta Sans'; font-weight:700; font-size:1.15rem;
  margin: 6px 0 2px; display:flex; align-items:center; gap:10px; }}
.section-title .bar {{ width:4px; height:20px; border-radius:99px; background:linear-gradient(180deg,{EMERALD},{TEAL}); }}
.muted {{ color:{MUTED}; font-size:.9rem; }}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title: str, subtitle: str, pills: list[str]) -> None:
    pill_html = "".join(f'<span class="pill">{p}</span>' for p in pills)
    st.markdown(
        f"""
        <div class="hero">
          <span class="eyebrow">● AI Portfolio Intelligence</span>
          <h1>{title}</h1>
          <p>{subtitle}</p>
          <div class="pills">{pill_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_row(cards: list[dict]) -> None:
    """cards: list of {label, value, sub, trend in ('up','down','neutral')}."""
    items = ""
    for c in cards:
        trend = c.get("trend", "neutral")
        sub = f'<div class="sub {trend}">{c["sub"]}</div>' if c.get("sub") else ""
        items += (
            f'<div class="kpi"><div class="label">{c["label"]}</div>'
            f'<div class="value">{c["value"]}</div>{sub}'
            f'<div class="accent"></div></div>'
        )
    st.markdown(f'<div class="kpi-grid">{items}</div>', unsafe_allow_html=True)


def section(title: str, caption: str | None = None) -> None:
    st.markdown(f'<div class="section-title"><span class="bar"></span>{title}</div>',
                unsafe_allow_html=True)
    if caption:
        st.markdown(f'<div class="muted">{caption}</div>', unsafe_allow_html=True)


def plotly_theme(fig):
    """Apply the dark brand styling to a Plotly figure."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=TEXT, size=13),
        margin=dict(l=10, r=10, t=50, b=10),
        title=dict(font=dict(family="Plus Jakarta Sans", size=16)),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        colorway=[EMERALD, TEAL, VIOLET, "#f472b6", "#fbbf24",
                  "#60a5fa", "#a3e635", "#fb7185", "#c084fc", "#2dd4bf"],
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,.06)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,.06)", zeroline=False)
    return fig
