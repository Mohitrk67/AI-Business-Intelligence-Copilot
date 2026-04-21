import sys
import re
from pathlib import Path

import streamlit as st
import pandas as pd

# Add project root to Python path so Streamlit can import from src
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from src.analytics.kpi_engine import load_data, calculate_kpis
from src.llm.analytics_context import build_analytics_context
from src.llm.qa_copilot import answer_business_question


# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="AI Business Intelligence Copilot",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# -----------------------------
# CUSTOM CSS
# -----------------------------
st.markdown("""
<style>
    html {
        scroll-behavior: smooth;
    }

    .stApp {
        background-color: #040b18;
    }

    .main {
        background-color: #040b18;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 4rem;
        padding-left: 3rem;
        padding-right: 3rem;
        max-width: 1450px;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .hero-card {
        background: linear-gradient(135deg, #12203f, #1f4db6);
        padding: 1.6rem 2rem;
        border-radius: 22px;
        color: white;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
    }

    .hero-title {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
        color: white;
        line-height: 1.2;
    }

    .hero-subtitle {
        font-size: 0.98rem;
        color: rgba(255, 255, 255, 0.88);
        margin: 0;
        line-height: 1.5;
    }

    .top-nav {
        display: flex;
        gap: 14px;
        flex-wrap: wrap;
        margin-top: 1rem;
        margin-bottom: 2.8rem;
    }

    .top-nav a {
        text-decoration: none;
        background: rgba(255, 255, 255, 0.06);
        color: #dce7ff;
        padding: 0.82rem 1.35rem;
        border-radius: 999px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        font-size: 1rem;
        font-weight: 600;
        letter-spacing: 0.1px;
        transition: all 0.25s ease;
        display: inline-block;
    }

    .top-nav a:hover {
        background: #1d4ed8;
        color: white;
        border-color: #3b82f6;
        transform: translateY(-1px);
        box-shadow: 0 8px 18px rgba(29, 78, 216, 0.28);
    }

    .section-anchor {
        position: relative;
        top: -80px;
        visibility: hidden;
    }

    .section-wrapper {
        margin-top: 1rem;
        margin-bottom: 4rem;
    }

    .section-title {
        font-size: 1.8rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.45rem;
        line-height: 1.2;
    }

    .section-subtitle {
        font-size: 1rem;
        color: #9fb0cf;
        margin-bottom: 1.6rem;
        line-height: 1.6;
    }

    .kpi-card {
        background: #f8fafc;
        padding: 1rem 1.2rem;
        border-radius: 18px;
        border: none;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.10);
        text-align: left;
    }

    .kpi-label {
        font-size: 0.9rem;
        color: #64748b;
        margin-bottom: 0.35rem;
    }

    .kpi-value {
        font-size: 1.7rem;
        font-weight: 700;
        color: #0f172a;
    }

    .info-card {
        background: transparent;
        padding: 0;
        border: none;
        box-shadow: none;
        color: #e2e8f0;
    }

    .info-heading {
        font-size: 1.05rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.8rem;
    }

    .small-muted {
        color: #9fb0cf;
        font-size: 0.95rem;
        line-height: 1.6;
    }

    .story-block {
        margin-top: 2.8rem;
        margin-bottom: 4.2rem;
    }

    .story-header {
        margin-bottom: 1rem;
    }

    .story-title {
        font-size: 1.55rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.35rem;
        line-height: 1.2;
    }

    .story-subtitle {
        font-size: 1rem;
        color: #9fb0cf;
        line-height: 1.6;
        margin-bottom: 1.2rem;
    }

    .story-chart-shell {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.72), rgba(8, 15, 28, 0.72));
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 24px;
        padding: 1.2rem;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.22);
        margin-bottom: 1.3rem;
    }

    .story-copy-box {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 18px;
        padding: 1.1rem 1.15rem;
        height: 100%;
    }

    .copy-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.55rem;
    }

    .copy-text {
        color: #d9e3f2;
        font-size: 0.95rem;
        line-height: 1.7;
    }

    .insights-hero {
        background: linear-gradient(135deg, #0f172a, #172554);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 24px;
        padding: 1.5rem 1.6rem;
        margin-bottom: 1.6rem;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.22);
    }

    .insights-hero-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: white;
        margin-bottom: 0.7rem;
    }

    .insights-hero-text {
        color: #dce6f7;
        font-size: 0.98rem;
        line-height: 1.8;
        white-space: pre-wrap;
    }

    .mini-insight-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 18px;
        padding: 1.1rem 1.15rem;
        margin-bottom: 1rem;
        height: 100%;
    }

    .mini-insight-title {
        color: white;
        font-size: 1rem;
        font-weight: 700;
        margin-bottom: 0.55rem;
    }

    .mini-insight-text {
        color: #d9e3f2;
        font-size: 0.94rem;
        line-height: 1.7;
    }

    div[data-testid="stTextInput"] label {
        color: #dce6f7 !important;
        font-weight: 600;
    }

    div[data-testid="stTextInput"] input {
        background-color: rgba(255, 255, 255, 0.04) !important;
        color: white !important;
        border-radius: 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
    }

    .conversation-heading {
        margin-top: 1rem;
        margin-bottom: 0.8rem;
        font-size: 1.5rem;
        font-weight: 700;
        color: white;
        line-height: 1.2;
    }

    .conversation-card {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.92), rgba(9, 16, 31, 0.92));
        border-radius: 18px;
        border: 1px solid rgba(255, 255, 255, 0.06);
        padding: 1.15rem 1.2rem;
        margin-bottom: 1rem;
        color: #e2e8f0;
    }

    .chat-answer {
        background: rgba(255, 255, 255, 0.04);
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        padding: 1rem 1.1rem;
        color: #f8fafc;
        margin-top: 0.8rem;
        line-height: 1.8;
        font-size: 0.98rem;
        white-space: pre-wrap;
    }

    .question-label {
        color: #ffffff;
        font-weight: 700;
        margin-bottom: 0.4rem;
    }

    .question-text {
        color: #dce6f7;
        line-height: 1.6;
    }

    .stMarkdown, .stText, p, li {
        color: inherit;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------
# HELPERS
# -----------------------------
@st.cache_data
def get_data(file_path):
    return load_data(file_path)


@st.cache_data
def get_kpis(df):
    return calculate_kpis(df)


@st.cache_data
def get_context(df):
    return build_analytics_context(df)


def render_kpi_card(label, value):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_header(anchor_id, title, subtitle):
    st.markdown(f'<div id="{anchor_id}" class="section-anchor"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-wrapper">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def end_section():
    st.markdown('</div>', unsafe_allow_html=True)


def render_story_section(title, subtitle, chart_path, what_text, implication_text, growth_text):
    st.markdown('<div class="story-block">', unsafe_allow_html=True)
    st.markdown('<div class="story-header">', unsafe_allow_html=True)
    st.markdown(f'<div class="story-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="story-subtitle">{subtitle}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="story-chart-shell">', unsafe_allow_html=True)
    if chart_path.exists():
        st.image(str(chart_path), use_container_width=True)
    else:
        st.warning(f"Missing chart: {chart_path.name}")
    st.markdown('</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="story-copy-box">
                <div class="copy-title">What this shows</div>
                <div class="copy-text">{what_text}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="story-copy-box">
                <div class="copy-title">Business implication</div>
                <div class="copy-text">{implication_text}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="story-copy-box">
                <div class="copy-title">Growth opportunity</div>
                <div class="copy-text">{growth_text}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True)


def clean_response(text):
    replacements = [
        "**Direct Answer**",
        "**Direct Answer:**",
        "Direct Answer:",
        "**Evidence from Data**",
        "Evidence from Data:",
        "**Business Implication**",
        "Business Implication:",
        "**",
    ]

    for item in replacements:
        text = text.replace(item, "")

    text = text.replace('"', '')
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?;:])', r'\\1', text)

    return text.strip()


# -----------------------------
# LOAD DATA
# -----------------------------
file_path = PROJECT_ROOT / "data" / "processed" / "cleaned_dataset.csv"
df = get_data(file_path)
kpis = get_kpis(df)
context = get_context(df)

charts_dir = PROJECT_ROOT / "outputs" / "charts"
insights_file = PROJECT_ROOT / "outputs" / "ai_generated_insights.txt"

category_chart = charts_dir / "category_revenue_chart.png"
channel_chart = charts_dir / "channel_revenue_chart.png"
state_chart = charts_dir / "state_revenue_chart.png"
trend_chart = charts_dir / "revenue_trend_chart.png"


# -----------------------------
# HERO HEADER
# -----------------------------
st.markdown("""
<div class="hero-card">
    <div class="hero-title">📊 AI Business Intelligence Copilot</div>
    <p class="hero-subtitle">
        Production-style analytics workspace for KPI monitoring, trend discovery,
        AI-generated insights, and natural language business Q&A.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="top-nav">
    <a href="#overview">Overview</a>
    <a href="#visual-analytics">Visual Analytics</a>
    <a href="#ai-insights">AI Insights</a>
    <a href="#ask-copilot">Ask Copilot</a>
</div>
""", unsafe_allow_html=True)


# -----------------------------
# OVERVIEW SECTION
# -----------------------------
section_header(
    "overview",
    "Executive Overview",
    "A consolidated snapshot of core sales KPIs and top-performing business signals."
)

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    render_kpi_card("Total Orders", f"{kpis['Total Orders']:,}")
with c2:
    render_kpi_card("Total Revenue", f"₹{kpis['Total Revenue']:,}")
with c3:
    render_kpi_card("Total Quantity Sold", f"{int(kpis['Total Quantity Sold']):,}")
with c4:
    render_kpi_card("Avg Order Value", f"₹{kpis['Average Order Value']:.2f}")
with c5:
    render_kpi_card("Avg Customer Age", f"{kpis['Average Customer Age']:.1f}")

st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)

col_left, col_right = st.columns([1.35, 1])

with col_left:
    st.markdown('<div class="info-card">', unsafe_allow_html=True)
    st.markdown('<div class="info-heading">Business Snapshot</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="small-muted">
            This dashboard gives a consolidated view of retail sales performance across KPIs,
            categories, geographies, channels, and time trends. It also layers AI-generated
            analysis on top of structured analytics to support faster decision-making.
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="info-card">', unsafe_allow_html=True)
    st.markdown('<div class="info-heading">Top Signals</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="small-muted">
            <strong style="color:white;">Top Category:</strong> {context['top_summary']['top_category']}<br><br>
            <strong style="color:white;">Top Channel:</strong> {context['top_summary']['top_channel']}<br><br>
            <strong style="color:white;">Top State:</strong> {context['top_summary']['top_state']}<br><br>
            <strong style="color:white;">Best Revenue Month:</strong> {context['top_summary']['best_revenue_month']}
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

end_section()


# -----------------------------
# VISUAL ANALYTICS SECTION
# -----------------------------
section_header(
    "visual-analytics",
    "Visual Analytics",
    "A guided analytics story that reveals performance one insight at a time as the user scrolls."
)

render_story_section(
    title="Revenue by Category",
    subtitle="Compare how different product categories contribute to the overall revenue mix.",
    chart_path=category_chart,
    what_text=(
        "This chart highlights which product categories are generating the highest revenue "
        "and which ones contribute less to the overall business mix."
    ),
    implication_text=(
        "A strong-performing category may deserve deeper strategic focus, while weaker categories "
        "may need pricing, assortment, or bundling changes to improve their share of revenue."
    ),
    growth_text=(
        "The business can grow faster by increasing inventory depth in high-performing categories, "
        "launching targeted promotions for mid-tier categories, and reassessing low-performing lines "
        "to improve revenue efficiency."
    )
)

render_story_section(
    title="Revenue by Channel",
    subtitle="Measure how each sales channel contributes to the business and where revenue concentration exists.",
    chart_path=channel_chart,
    what_text=(
        "This chart compares the relative strength of each sales channel and reveals which channels "
        "the business relies on most for revenue generation."
    ),
    implication_text=(
        "Heavy dependence on one channel can create concentration risk, while underperforming channels "
        "may indicate weak customer engagement, poor distribution strategy, or low conversion."
    ),
    growth_text=(
        "The business can improve growth by investing more in high-converting channels, optimizing "
        "campaigns for weaker ones, and checking whether the underperformance is caused by pricing, "
        "reach, customer experience, or conversion quality."
    )
)

render_story_section(
    title="Top States by Revenue",
    subtitle="Understand which geographies are driving the largest revenue contribution across the market.",
    chart_path=state_chart,
    what_text=(
        "This chart identifies the strongest performing states and helps reveal geographic concentration "
        "in the revenue base."
    ),
    implication_text=(
        "If only a few regions are driving most of the revenue, the business may be leaving growth on the table "
        "in underpenetrated states."
    ),
    growth_text=(
        "The business can grow by replicating successful regional strategies in weaker states, strengthening "
        "local marketing, improving fulfillment reach, and tailoring offers based on geographic demand patterns."
    )
)

render_story_section(
    title="Monthly Revenue Trend",
    subtitle="Track revenue movement over time and identify seasonality, peaks, dips, and timing patterns.",
    chart_path=trend_chart,
    what_text=(
        "This trend shows how revenue changes over time and helps identify seasonal patterns, strong periods, "
        "and possible slowdowns."
    ),
    implication_text=(
        "Repeated peaks and dips may reflect seasonality, campaign effectiveness, or supply-side issues. "
        "Understanding that pattern improves planning and budget allocation."
    ),
    growth_text=(
        "The business can improve growth by planning campaigns ahead of strong months, running retention initiatives "
        "during slower periods, and using trend patterns to better forecast inventory, staffing, and marketing spend."
    )
)

end_section()


# -----------------------------
# AI INSIGHTS SECTION
# -----------------------------
section_header(
    "ai-insights",
    "AI Insights",
    "An executive-friendly interpretation layer built on top of your structured analytics."
)

if insights_file.exists():
    with open(insights_file, "r", encoding="utf-8") as file:
        insights_text = file.read()

    st.markdown(
        f"""
        <div class="insights-hero">
            <div class="insights-hero-title">Executive Insight Summary</div>
            <div class="insights-hero-text">{insights_text}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    insight_col1, insight_col2, insight_col3 = st.columns(3)

    with insight_col1:
        st.markdown(
            """
            <div class="mini-insight-card">
                <div class="mini-insight-title">Performance Focus</div>
                <div class="mini-insight-text">
                    Identify which categories, channels, and states are currently pulling the highest revenue,
                    then use them as benchmarks for the rest of the business.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with insight_col2:
        st.markdown(
            """
            <div class="mini-insight-card">
                <div class="mini-insight-title">Risk Signal</div>
                <div class="mini-insight-text">
                    Revenue concentration in a small number of categories or channels may create exposure.
                    The business should monitor weaker segments before they become structural gaps.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with insight_col3:
        st.markdown(
            """
            <div class="mini-insight-card">
                <div class="mini-insight-title">Recommended Action</div>
                <div class="mini-insight-text">
                    Use the analytics and AI layer together to decide where to invest, what to optimize,
                    and how to improve channel mix, regional expansion, and campaign timing.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
else:
    st.warning("AI insights file not found: ai_generated_insights.txt")

end_section()


# -----------------------------
# ASK COPILOT SECTION
# -----------------------------
section_header(
    "ask-copilot",
    "Ask Copilot",
    "Ask performance, trend, category, channel, or geography-based business questions."
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.form(key="copilot_form"):
    user_question = st.text_input(
        "Your business question",
        placeholder="Example: Which sales channel is performing poorly, and what could be the business implication?"
    )

    col_a, col_b = st.columns([1, 5])
    ask_clicked = col_a.form_submit_button("Ask Copilot")
    clear_clicked = col_b.form_submit_button("Clear Chat")

if clear_clicked:
    st.session_state.chat_history = []

if ask_clicked:
    if user_question.strip():
        with st.spinner("Analyzing business context and generating answer..."):
            try:
                answer = answer_business_question(context, user_question)
                st.session_state.chat_history.append(
                    {"question": user_question, "answer": clean_response(answer)}
                )
            except Exception as e:
                st.error(f"Error generating answer: {e}")
    else:
        st.warning("Please enter a question before clicking Ask Copilot.")

if st.session_state.chat_history:
    st.markdown('<div class="conversation-heading">Conversation</div>', unsafe_allow_html=True)

    for item in reversed(st.session_state.chat_history):
        st.markdown('<div class="conversation-card">', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="question-label">Question</div>
            <div class="question-text">{item['question']}</div>
            """,
            unsafe_allow_html=True
        )
        st.markdown(f'<div class="chat-answer">{item["answer"]}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

end_section()