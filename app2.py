"""
Global Tech Workforce Intelligence Dashboard
---------------------------------------------
A market-intelligence style Streamlit application tracking layoffs,
hiring trends, AI transformation, and business performance across the
global tech sector.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.io as pio
import plotly.graph_objects as go
from datetime import datetime

# =================================================================
# PAGE CONFIG
# =================================================================
st.set_page_config(
    page_title="Workforce Intel | Global Tech",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =================================================================
# DESIGN TOKENS
# =================================================================
BG        = "#0a0e17"
SURFACE   = "#111827"
SURFACE2  = "#161f34"
BORDER    = "#232d45"
TEXT      = "#e7ebf3"
MUTED     = "#8b96ad"
GOLD      = "#c9a227"
TEAL      = "#35c9c1"
DANGER    = "#e5636a"
SUCCESS   = "#34d399"

CATEGORICAL = [GOLD, TEAL, "#7c9ce6", "#e5636a", "#34d399", "#c084fc", "#f0a35b"]
SEQUENTIAL_GOLD = ["#3a2f0d", "#5c4a15", "#8a701e", "#c9a227", "#e8c65a", "#f5dd8f"]
SEQUENTIAL_TEAL = ["#0d2b29", "#134945", "#1d7671", "#35c9c1", "#79dcd6", "#b3ede9"]
DIVERGING = ["#e5636a", "#3a2f2f", "#161f34", "#134945", "#35c9c1"]

# =================================================================
# GLOBAL CSS
# =================================================================
st.markdown(f"""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
    html, body, [class*="css"] {{ font-family: 'Inter', sans-serif; }}
    .stApp {{ background-color: {BG}; }}
    #MainMenu, footer {{ visibility: hidden; }}

    [data-testid="stSidebar"] {{
        background-color: {SURFACE};
        border-right: 1px solid {BORDER};
    }}
    [data-testid="stSidebar"] .stMultiSelect label,
    [data-testid="stSidebar"] p {{
        color: {MUTED} !important;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
    }}

    h1, h2, h3, h4 {{ color: {TEXT} !important; font-family: 'Inter', sans-serif; }}
    p, span, label, div {{ color: {TEXT}; }}

    /* ---- Header ---- */
    .brand-eyebrow {{
        color: {GOLD};
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        margin-bottom: 2px;
    }}
    .brand-title {{
        color: {TEXT};
        font-size: 30px;
        font-weight: 800;
        letter-spacing: -0.01em;
        margin: 0;
    }}
    .brand-sub {{
        color: {MUTED};
        font-size: 14px;
        margin-top: 4px;
    }}
    .accent-rule {{
        height: 2px;
        width: 100%;
        margin: 16px 0 22px 0;
        background: linear-gradient(90deg, {GOLD} 0%, {TEAL} 45%, {BORDER} 100%);
        border-radius: 2px;
    }}

    /* ---- KPI Cards ---- */
    .kpi-card {{
        background: {SURFACE2};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 16px 18px;
        height: 100%;
    }}
    .kpi-label {{
        color: {MUTED};
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        margin-bottom: 8px;
    }}
    .kpi-value {{
        font-family: 'IBM Plex Mono', monospace;
        color: {TEXT};
        font-size: 26px;
        font-weight: 600;
        line-height: 1;
    }}
    .kpi-delta {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 12px;
        margin-top: 8px;
        font-weight: 500;
    }}
    .kpi-delta-up {{ color: {SUCCESS}; }}
    .kpi-delta-down {{ color: {DANGER}; }}
    .kpi-delta-flat {{ color: {MUTED}; }}

    /* ---- Section labels ---- */
    .section-eyebrow {{
        color: {TEAL};
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin: 6px 0 10px 0;
        border-left: 3px solid {TEAL};
        padding-left: 10px;
    }}

    /* ---- Tabs ---- */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        border-bottom: 1px solid {BORDER};
    }}
    .stTabs [data-baseweb="tab"] {{
        color: {MUTED};
        font-size: 13px;
        font-weight: 600;
        letter-spacing: 0.03em;
        text-transform: uppercase;
        padding: 10px 16px;
    }}
    .stTabs [aria-selected="true"] {{
        color: {GOLD} !important;
        border-bottom: 2px solid {GOLD} !important;
    }}

    /* ---- Misc widgets ---- */
    .stButton button {{
        background-color: {SURFACE2};
        color: {TEXT};
        border: 1px solid {BORDER};
        border-radius: 8px;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    .stButton button:hover {{
        border-color: {GOLD};
        color: {GOLD};
    }}
    .stDownloadButton button {{
        background-color: {SURFACE2};
        color: {GOLD};
        border: 1px solid {GOLD};
        border-radius: 8px;
        font-size: 12px;
        font-weight: 600;
    }}
    hr {{ border-color: {BORDER}; }}
    .footer-note {{
        color: {MUTED};
        font-size: 12px;
        text-align: center;
        padding: 18px 0 6px 0;
    }}
</style>
""", unsafe_allow_html=True)

# =================================================================
# PLOTLY TEMPLATE (single source of truth for all chart styling)
# =================================================================
corporate_template = go.layout.Template()
corporate_template.layout = go.Layout(
    paper_bgcolor=SURFACE2,
    plot_bgcolor=SURFACE2,
    font=dict(family="Inter, sans-serif", color=TEXT, size=12),
    title=dict(font=dict(family="Inter, sans-serif", color=TEXT, size=15), x=0.02, xanchor="left"),
    colorway=CATEGORICAL,
    xaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER, tickfont=dict(color=MUTED)),
    yaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER, tickfont=dict(color=MUTED)),
    legend=dict(font=dict(color=MUTED, size=11), bgcolor="rgba(0,0,0,0)"),
    margin=dict(l=10, r=10, t=48, b=10),
    hoverlabel=dict(bgcolor=SURFACE, font=dict(family="IBM Plex Mono, monospace", color=TEXT)),
)
pio.templates["corporate_dark"] = corporate_template
TEMPLATE = "corporate_dark"


def finalize(fig, height=360):
    """Apply consistent sizing across every chart in the app."""
    fig.update_layout(height=height)
    return fig


# =================================================================
# KPI CARD RENDERER
# =================================================================
def kpi_row(items):
    """items: list of dicts with keys label, value, delta (optional str), trend ('up'/'down'/None)."""
    cols = st.columns(len(items))
    for col, item in zip(cols, items):
        delta_html = ""
        if item.get("delta"):
            cls = {"up": "kpi-delta-up", "down": "kpi-delta-down"}.get(item.get("trend"), "kpi-delta-flat")
            arrow = {"up": "▲", "down": "▼"}.get(item.get("trend"), "•")
            delta_html = f'<div class="kpi-delta {cls}">{arrow} {item["delta"]}</div>'
        with col:
            st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label">{item['label']}</div>
                    <div class="kpi-value">{item['value']}</div>
                    {delta_html}
                </div>
            """, unsafe_allow_html=True)


def section_header(text):
    st.markdown(f'<div class="section-eyebrow">{text}</div>', unsafe_allow_html=True)


def pct_delta(current, baseline):
    """Return (formatted string, trend) comparing current vs baseline."""
    if baseline == 0:
        return None, None
    change = (current - baseline) / abs(baseline) * 100
    trend = "up" if change > 0.05 else ("down" if change < -0.05 else "flat")
    return f"{change:+.1f}% vs full dataset", trend


# =================================================================
# DATA LOADING
# =================================================================
@st.cache_data
def load_data():
    data = pd.read_csv("tech_layoffs_hiring_trends_elite_v2.csv")
    data.drop_duplicates(inplace=True)
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    data["month"] = pd.Categorical(data["month"], categories=month_order, ordered=True)
    return data

try:
    df = load_data()
except FileNotFoundError:
    st.error("Data file `tech_layoffs_hiring_trends_elite_v2.csv` not found in the app directory.")
    st.stop()

# =================================================================
# SIDEBAR — FILTERS
# =================================================================
with st.sidebar:
    st.markdown(f'<div class="brand-eyebrow">◆ WORKFORCE INTEL</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="color:{MUTED};font-size:13px;margin-bottom:18px;">Filter scope</div>', unsafe_allow_html=True)

    years = sorted(df["year"].unique())
    industries = sorted(df["industry"].unique())
    countries = sorted(df["country"].unique())
    sizes = sorted(df["company_size"].unique())

    sel_years = st.multiselect("Year", years, default=years)
    sel_industries = st.multiselect("Industry", industries, default=industries)
    sel_countries = st.multiselect("Country", countries, default=countries)
    sel_sizes = st.multiselect("Company size", sizes, default=sizes)

    st.markdown("<hr>", unsafe_allow_html=True)
    reset = st.button("Reset filters", use_container_width=True)
    if reset:
        st.rerun()

mask = (
    df["year"].isin(sel_years)
    & df["industry"].isin(sel_industries)
    & df["country"].isin(sel_countries)
    & df["company_size"].isin(sel_sizes)
)
fdf = df[mask]

with st.sidebar:
    st.markdown(f'<div style="color:{MUTED};font-size:12px;margin-top:12px;">Records in view</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-family:\'IBM Plex Mono\',monospace;color:{GOLD};font-size:22px;">{len(fdf):,} <span style="color:{MUTED};font-size:13px;">/ {len(df):,}</span></div>', unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    st.download_button(
        "↓ Download filtered CSV",
        data=fdf.to_csv(index=False).encode("utf-8"),
        file_name="workforce_intel_filtered.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.markdown(f'<div class="footer-note">Data: 2024–2026 · {df["company_name"].nunique()} companies · 7 industries</div>', unsafe_allow_html=True)

if fdf.empty:
    st.warning("No records match the current filter scope. Adjust your selection in the sidebar.")
    st.stop()

# =================================================================
# HEADER
# =================================================================
st.markdown('<div class="brand-eyebrow">◆ GLOBAL TECH SECTOR</div>', unsafe_allow_html=True)
st.markdown('<p class="brand-title">Workforce Intelligence Dashboard</p>', unsafe_allow_html=True)
st.markdown(
    f'<p class="brand-sub">Layoffs, hiring velocity, AI transformation and business performance '
    f'across {fdf["company_name"].nunique()} companies · Last refreshed {datetime.now().strftime("%d %b %Y")}</p>',
    unsafe_allow_html=True,
)
st.markdown('<div class="accent-rule"></div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "Executive Overview",
    "Layoff & Hiring Analytics",
    "AI Transformation",
    "Business Performance",
])

# =================================================================
# TAB 1 — EXECUTIVE OVERVIEW
# =================================================================
with tab1:
    section_header("Key Metrics")
    d1, t1 = pct_delta(fdf["layoffs_count"].sum() / len(fdf), df["layoffs_count"].sum() / len(df))
    d2, t2 = pct_delta(fdf["open_roles"].sum() / len(fdf), df["open_roles"].sum() / len(df))
    d3, t3 = pct_delta(fdf["job_security_score"].mean(), df["job_security_score"].mean())

    kpi_row([
        {"label": "Total Records", "value": f"{len(fdf):,}"},
        {"label": "Companies Tracked", "value": f"{fdf['company_name'].nunique():,}"},
        {"label": "Total Layoffs", "value": f"{fdf['layoffs_count'].sum():,}", "delta": d1, "trend": t1},
        {"label": "Total Open Roles", "value": f"{fdf['open_roles'].sum():,}", "delta": d2, "trend": t2},
        {"label": "Avg Job Security", "value": f"{fdf['job_security_score'].mean():.1f}/10", "delta": d3, "trend": t3},
    ])

    st.markdown("###")
    section_header("Sector Composition")
    col1, col2 = st.columns(2)
    with col1:
        ind_counts = fdf["industry"].value_counts().reset_index()
        ind_counts.columns = ["industry", "count"]
        fig = px.bar(ind_counts, x="count", y="industry", orientation="h",
                     title="Industry Distribution", template=TEMPLATE,
                     color="count", color_continuous_scale=SEQUENTIAL_GOLD)
        fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Companies")
        fig.update_yaxes(categoryorder="total ascending")
        st.plotly_chart(finalize(fig), use_container_width=True)

    with col2:
        c_counts = fdf["country"].value_counts().reset_index()
        c_counts.columns = ["country", "count"]
        fig = px.bar(c_counts, x="count", y="country", orientation="h",
                     title="Country-wise Company Distribution", template=TEMPLATE,
                     color="count", color_continuous_scale=SEQUENTIAL_TEAL)
        fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Companies")
        fig.update_yaxes(categoryorder="total ascending")
        st.plotly_chart(finalize(fig), use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        size_counts = fdf["company_size"].value_counts().reset_index()
        size_counts.columns = ["company_size", "count"]
        fig = px.bar(size_counts, x="company_size", y="count",
                     title="Company Size Distribution", template=TEMPLATE,
                     color="company_size", color_discrete_sequence=CATEGORICAL)
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Companies")
        st.plotly_chart(finalize(fig), use_container_width=True)

    with col4:
        ht_counts = fdf["hiring_trend"].value_counts().reset_index()
        ht_counts.columns = ["hiring_trend", "count"]
        fig = px.bar(ht_counts, x="hiring_trend", y="count",
                     title="Overall Hiring Trend", template=TEMPLATE,
                     color="hiring_trend", color_discrete_sequence=CATEGORICAL)
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Companies")
        st.plotly_chart(finalize(fig), use_container_width=True)

    section_header("Market Signal")
    col5, col6 = st.columns(2)
    with col5:
        fig = px.pie(fdf, names="market_condition", title="Business Environment",
                     template=TEMPLATE, hole=0.6, color_discrete_sequence=CATEGORICAL)
        fig.update_traces(textfont=dict(color=TEXT))
        st.plotly_chart(finalize(fig), use_container_width=True)

    with col6:
        top_ind = fdf.groupby("industry")["layoffs_count"].sum().sort_values().reset_index()
        fig = px.bar(top_ind, x="layoffs_count", y="industry", orientation="h",
                     title="Industries with Highest Layoffs", template=TEMPLATE,
                     color="layoffs_count", color_continuous_scale=["#3a2f2f", DANGER])
        fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Total Layoffs")
        st.plotly_chart(finalize(fig), use_container_width=True)

    top_country_roles = fdf.groupby("country")["open_roles"].sum().sort_values().reset_index()
    fig = px.bar(top_country_roles, x="open_roles", y="country", orientation="h",
                 title="Countries with Most Job Openings", template=TEMPLATE,
                 color="open_roles", color_continuous_scale=SEQUENTIAL_TEAL)
    fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Total Open Roles")
    st.plotly_chart(finalize(fig, height=420), use_container_width=True)

# =================================================================
# TAB 2 — LAYOFF & HIRING ANALYTICS
# =================================================================
with tab2:
    section_header("Key Metrics")
    kpi_row([
        {"label": "Total Layoffs", "value": f"{fdf['layoffs_count'].sum():,}"},
        {"label": "Avg Layoff %", "value": f"{fdf['layoff_percentage'].mean():.2f}%"},
        {"label": "Peak Single Event", "value": f"{fdf['layoffs_count'].max():,}"},
        {"label": "Top Reason", "value": fdf["reason_for_layoffs"].mode()[0]},
    ])

    st.markdown("###")
    section_header("Distributions")
    col1, col2 = st.columns(2)
    with col1:
        fig = px.histogram(fdf, x="layoffs_count", nbins=40, title="Layoffs Count Distribution",
                            template=TEMPLATE, color_discrete_sequence=[GOLD])
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col2:
        fig = px.histogram(fdf, x="layoff_percentage", nbins=40, title="Layoff Percentage Distribution",
                            template=TEMPLATE, color_discrete_sequence=[TEAL])
        st.plotly_chart(finalize(fig), use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig = px.box(fdf, x="industry", y="layoff_percentage", title="Layoff % by Industry",
                     template=TEMPLATE, color="industry", color_discrete_sequence=CATEGORICAL)
        fig.update_layout(showlegend=False, xaxis_tickangle=-35, xaxis_title="")
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col4:
        fig = px.box(fdf, x="company_size", y="layoff_percentage", title="Layoff % by Company Size",
                     template=TEMPLATE, color="company_size", color_discrete_sequence=CATEGORICAL)
        fig.update_layout(showlegend=False, xaxis_title="")
        st.plotly_chart(finalize(fig), use_container_width=True)

    fig = px.violin(fdf, x="country", y="layoff_percentage", title="Layoff % Distribution by Country",
                     template=TEMPLATE, box=True, color="country", color_discrete_sequence=CATEGORICAL)
    fig.update_layout(showlegend=False, xaxis_tickangle=-50, xaxis_title="")
    st.plotly_chart(finalize(fig, height=400), use_container_width=True)

    section_header("Relationships & Drivers")
    col5, col6 = st.columns(2)
    with col5:
        fig = px.scatter(fdf, x="layoffs_count", y="open_roles", title="Layoffs vs Open Roles",
                          template=TEMPLATE, color="industry", opacity=0.65,
                          color_discrete_sequence=CATEGORICAL)
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col6:
        reason_counts = fdf["reason_for_layoffs"].value_counts().reset_index()
        reason_counts.columns = ["reason", "count"]
        fig = px.bar(reason_counts, x="reason", y="count", title="Major Layoff Reasons",
                     template=TEMPLATE, color="count", color_continuous_scale=["#3a2f2f", DANGER])
        fig.update_layout(coloraxis_showscale=False, xaxis_tickangle=-35, xaxis_title="", yaxis_title="")
        st.plotly_chart(finalize(fig), use_container_width=True)

    fig = px.bar(fdf.groupby("hiring_trend")["open_roles"].mean().reset_index(),
                 x="hiring_trend", y="open_roles", title="Avg Open Roles by Hiring Trend",
                 template=TEMPLATE, color="hiring_trend", color_discrete_sequence=CATEGORICAL)
    fig.update_layout(showlegend=False, xaxis_title="")
    st.plotly_chart(finalize(fig), use_container_width=True)

# =================================================================
# TAB 3 — AI TRANSFORMATION
# =================================================================
with tab3:
    section_header("Key Metrics")
    kpi_row([
        {"label": "Avg AI Adoption", "value": f"{fdf['ai_adoption_level'].mean():.2f}"},
        {"label": "Avg Replacement Risk", "value": f"{fdf['ai_replacement_risk'].mean():.2f}"},
        {"label": "Avg Automation Impact", "value": f"{fdf['ai_automation_impact'].mean():.2f}"},
        {"label": "Avg Job Security", "value": f"{fdf['job_security_score'].mean():.2f}"},
        {"label": "Avg Sentiment", "value": f"{fdf['employee_sentiment'].mean():.2f}"},
    ])

    st.markdown("###")
    section_header("AI Exposure Distributions")
    col1, col2, col3 = st.columns(3)
    with col1:
        fig = px.histogram(fdf, x="ai_adoption_level", nbins=20, title="AI Adoption Level",
                            template=TEMPLATE, color_discrete_sequence=[GOLD])
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col2:
        fig = px.histogram(fdf, x="ai_replacement_risk", nbins=20, title="AI Replacement Risk",
                            template=TEMPLATE, color_discrete_sequence=[DANGER])
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col3:
        fig = px.histogram(fdf, x="ai_automation_impact", nbins=20, title="AI Automation Impact",
                            template=TEMPLATE, color_discrete_sequence=[TEAL])
        st.plotly_chart(finalize(fig), use_container_width=True)

    section_header("AI Impact on Workforce")
    col4, col5 = st.columns(2)
    with col4:
        sample = fdf.sample(min(500, len(fdf)), random_state=42)
        fig = px.scatter(sample, x="ai_adoption_level", y="layoffs_count",
                          title="AI Adoption vs Layoffs Count", template=TEMPLATE,
                          color="industry", opacity=0.65, color_discrete_sequence=CATEGORICAL)
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col5:
        sample2 = fdf.sample(min(500, len(fdf)), random_state=42)
        fig = px.scatter(sample2, x="ai_replacement_risk", y="job_security_score",
                          title="AI Replacement Risk vs Job Security", template=TEMPLATE,
                          color="industry", opacity=0.65, color_discrete_sequence=CATEGORICAL)
        st.plotly_chart(finalize(fig), use_container_width=True)

    col6, col7 = st.columns(2)
    with col6:
        fig = px.box(fdf, x="industry", y="ai_adoption_level", title="AI Adoption Level by Industry",
                     template=TEMPLATE, color="industry", color_discrete_sequence=CATEGORICAL)
        fig.update_layout(showlegend=False, xaxis_tickangle=-35, xaxis_title="")
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col7:
        fig = px.violin(fdf, x="company_size", y="ai_adoption_level", title="AI Adoption Level by Company Size",
                         template=TEMPLATE, box=True, color="company_size", color_discrete_sequence=CATEGORICAL)
        fig.update_layout(showlegend=False, xaxis_title="")
        st.plotly_chart(finalize(fig), use_container_width=True)

    section_header("Correlation Structure")
    numeric_cols = ["layoffs_count", "layoff_percentage", "ai_automation_impact", "ai_replacement_risk",
                     "open_roles", "remote_jobs_percentage", "stock_growth_percent", "revenue_growth_percent",
                     "salary_budget_change", "ai_adoption_level", "employee_sentiment", "job_security_score"]
    corr = fdf[numeric_cols].corr()
    fig = px.imshow(corr, text_auto=".2f", title="Correlation Heatmap — All Numeric Features",
                     template=TEMPLATE, color_continuous_scale=DIVERGING, aspect="auto")
    fig.update_traces(textfont=dict(size=10))
    st.plotly_chart(finalize(fig, height=560), use_container_width=True)

# =================================================================
# TAB 4 — BUSINESS PERFORMANCE
# =================================================================
with tab4:
    section_header("Key Metrics")
    kpi_row([
        {"label": "Avg Revenue Growth", "value": f"{fdf['revenue_growth_percent'].mean():.2f}%"},
        {"label": "Avg Stock Growth", "value": f"{fdf['stock_growth_percent'].mean():.2f}%"},
        {"label": "Avg Salary Budget Δ", "value": f"{fdf['salary_budget_change'].mean():.2f}%"},
        {"label": "Avg Sentiment", "value": f"{fdf['employee_sentiment'].mean():.2f}/10"},
    ])

    st.markdown("###")
    section_header("Performance Distributions")
    col1, col2 = st.columns(2)
    with col1:
        fig = px.histogram(fdf, x="revenue_growth_percent", nbins=30, title="Revenue Growth Distribution",
                            template=TEMPLATE, color_discrete_sequence=[SUCCESS])
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col2:
        fig = px.histogram(fdf, x="stock_growth_percent", nbins=30, title="Stock Growth Distribution",
                            template=TEMPLATE, color_discrete_sequence=[TEAL])
        st.plotly_chart(finalize(fig), use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig = px.histogram(fdf, x="employee_sentiment", nbins=30, title="Employee Sentiment Distribution",
                            template=TEMPLATE, color_discrete_sequence=[GOLD])
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col4:
        fig = px.histogram(fdf, x="job_security_score", nbins=30, title="Job Security Score Distribution",
                            template=TEMPLATE, color_discrete_sequence=["#c084fc"])
        st.plotly_chart(finalize(fig), use_container_width=True)

    section_header("Cross-Metric Relationships")
    sample = fdf.sample(min(1000, len(fdf)), random_state=42)
    col5, col6 = st.columns(2)
    with col5:
        fig = px.scatter(sample, x="revenue_growth_percent", y="stock_growth_percent",
                          title="Revenue Growth vs Stock Growth", template=TEMPLATE,
                          color="market_condition", opacity=0.7, color_discrete_sequence=CATEGORICAL)
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col6:
        fig = px.scatter(sample, x="revenue_growth_percent", y="layoffs_count",
                          title="Revenue Growth vs Layoffs Count", template=TEMPLATE,
                          color="market_condition", opacity=0.7, color_discrete_sequence=CATEGORICAL)
        st.plotly_chart(finalize(fig), use_container_width=True)

    col7, col8 = st.columns(2)
    with col7:
        fig = px.scatter(sample, x="salary_budget_change", y="employee_sentiment",
                          title="Salary Budget Change vs Employee Sentiment", template=TEMPLATE,
                          color="hiring_trend", opacity=0.7, color_discrete_sequence=CATEGORICAL)
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col8:
        fig = px.scatter(sample, x="remote_jobs_percentage", y="employee_sentiment",
                          title="Remote Jobs % vs Employee Sentiment", template=TEMPLATE,
                          color="hiring_trend", opacity=0.7, color_discrete_sequence=CATEGORICAL)
        st.plotly_chart(finalize(fig), use_container_width=True)

    col9, col10 = st.columns(2)
    with col9:
        fig = px.box(fdf, x="market_condition", y="revenue_growth_percent", title="Revenue Growth by Market Condition",
                     template=TEMPLATE, color="market_condition", color_discrete_sequence=CATEGORICAL)
        fig.update_layout(showlegend=False, xaxis_title="")
        st.plotly_chart(finalize(fig), use_container_width=True)
    with col10:
        fig = px.box(fdf, x="hiring_trend", y="employee_sentiment", title="Employee Sentiment by Hiring Trend",
                     template=TEMPLATE, color="hiring_trend", color_discrete_sequence=CATEGORICAL)
        fig.update_layout(showlegend=False, xaxis_title="")
        st.plotly_chart(finalize(fig), use_container_width=True)

    fig = px.violin(fdf, x="country", y="salary_budget_change", title="Salary Budget Change by Country",
                     template=TEMPLATE, box=True, color="country", color_discrete_sequence=CATEGORICAL)
    fig.update_layout(showlegend=False, xaxis_tickangle=-50, xaxis_title="")
    st.plotly_chart(finalize(fig, height=400), use_container_width=True)

    section_header("Correlation Structure")
    numeric_cols2 = ["layoffs_count", "layoff_percentage", "open_roles", "remote_jobs_percentage",
                      "stock_growth_percent", "revenue_growth_percent", "salary_budget_change",
                      "ai_adoption_level", "employee_sentiment", "job_security_score"]
    corr2 = fdf[numeric_cols2].corr()
    fig = px.imshow(corr2, text_auto=".2f", title="Business Performance Correlation Heatmap",
                     template=TEMPLATE, color_continuous_scale=DIVERGING, aspect="auto")
    fig.update_traces(textfont=dict(size=10))
    st.plotly_chart(finalize(fig, height=560), use_container_width=True)

# =================================================================
# FOOTER
# =================================================================
st.markdown('<div class="accent-rule"></div>', unsafe_allow_html=True)
st.markdown(
    '<div class="footer-note">Global Tech Workforce Intelligence Dashboard · '
    'Built with Streamlit &amp; Plotly · Data is illustrative</div>',
    unsafe_allow_html=True,
)
