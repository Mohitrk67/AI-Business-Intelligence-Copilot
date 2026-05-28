import sys
import re
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from src.analytics.kpi_engine import load_data, calculate_kpis
from src.llm.analytics_context import build_analytics_context
from src.llm.qa_copilot import answer_business_question
from src.llm.insight_generator import generate_executive_insights
from src.ingestion.schema_mapper import (
    load_multiple_uploaded_files,
    suggest_column_mapping,
    normalize_dataframe,
    detect_currency,
    INTERNAL_FIELDS
)
from src.preprocessing.data_cleaner import clean_data


st.set_page_config(
    page_title="AI Business Intelligence Copilot",
    page_icon="BI",
    layout="wide",
    initial_sidebar_state="collapsed"
)


st.markdown("""
<style>
    html { scroll-behavior: smooth; }
    .stApp { background-color: #040b18; }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 4rem;
        padding-left: 3rem;
        padding-right: 3rem;
        max-width: 1450px;
    }
    header[data-testid="stHeader"] { background: transparent; }

    .hero-card {
        background: linear-gradient(135deg, #12203f, #1f4db6);
        padding: 1.6rem 2rem;
        border-radius: 22px;
        color: white;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.25);
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
        color: white;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        color: rgba(255,255,255,0.88);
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
        background: rgba(255,255,255,0.06);
        color: #dce7ff;
        padding: 0.82rem 1.35rem;
        border-radius: 999px;
        border: 1px solid rgba(255,255,255,0.08);
        font-size: 1rem;
        font-weight: 600;
        transition: all 0.25s ease;
        display: inline-block;
    }
    .top-nav a:hover {
        background: #1d4ed8;
        color: white;
        border-color: #3b82f6;
        transform: translateY(-1px);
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
        box-shadow: 0 6px 18px rgba(0,0,0,0.10);
        text-align: left;
        margin-bottom: 1rem;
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
        margin-top: 3rem;
        margin-bottom: 4.4rem;
    }
    .story-title {
        font-size: 1.65rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.35rem;
    }
    .story-subtitle {
        font-size: 1rem;
        color: #9fb0cf;
        line-height: 1.6;
        margin-bottom: 1.2rem;
    }
    .story-chart-shell {
        background: linear-gradient(180deg, rgba(15,23,42,0.86), rgba(8,15,28,0.86));
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 26px;
        padding: 1.4rem;
        box-shadow: 0 16px 38px rgba(0,0,0,0.24);
        margin-bottom: 1.4rem;
    }
    .chart-note {
        color: #94a3b8;
        font-size: 0.9rem;
        margin-top: 0.8rem;
    }
    .metric-card {
        background: #f8fafc;
        border-radius: 14px;
        padding: 1rem 1.05rem;
        margin-bottom: 1rem;
        box-shadow: 0 6px 16px rgba(0,0,0,0.12);
        min-height: 112px;
    }
    .metric-card-label {
        color: #475569;
        font-size: 0.86rem;
        font-weight: 600;
        line-height: 1.35;
        margin-bottom: 0.55rem;
        word-break: break-word;
    }
    .metric-card-value {
        color: #0f172a;
        font-size: 1.35rem;
        font-weight: 750;
        line-height: 1.2;
    }
    .story-copy-box, .insight-card {
        background: rgba(255,255,255,0.035);
        border: 1px solid rgba(255,255,255,0.055);
        border-radius: 18px;
        padding: 1.1rem 1.15rem;
        height: 100%;
    }
    .copy-title, .insight-card-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.55rem;
    }
    .copy-text, .insight-card-text {
        color: #d9e3f2;
        font-size: 0.95rem;
        line-height: 1.7;
    }
    .insights-hero {
        background: linear-gradient(135deg, #0f172a, #172554);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 24px;
        padding: 1.5rem 1.6rem;
        margin-bottom: 1.6rem;
        box-shadow: 0 12px 28px rgba(0,0,0,0.22);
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
    .prompt-help {
        color: #9fb0cf;
        font-size: 0.95rem;
        margin-bottom: 1rem;
        line-height: 1.6;
    }
    .conversation-heading {
        margin-top: 1rem;
        margin-bottom: 0.8rem;
        font-size: 1.5rem;
        font-weight: 700;
        color: white;
    }
    .conversation-card {
        background: linear-gradient(180deg, rgba(15,23,42,0.92), rgba(9,16,31,0.92));
        border-radius: 18px;
        border: 1px solid rgba(255,255,255,0.06);
        padding: 1.15rem 1.2rem;
        margin-bottom: 1rem;
        color: #e2e8f0;
    }
    .chat-answer {
        background: rgba(255,255,255,0.04);
        border-radius: 14px;
        border: 1px solid rgba(255,255,255,0.05);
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
    div[data-testid="stTextInput"] label {
        color: #dce6f7 !important;
        font-weight: 600;
    }
    div[data-testid="stTextInput"] input {
        background-color: rgba(255,255,255,0.04) !important;
        color: white !important;
        border-radius: 14px !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
    }
    .stMarkdown, .stText, p, li { color: inherit; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def get_data(file_path):
    return load_data(file_path)


@st.cache_data
def get_kpis(df):
    return calculate_kpis(df)


@st.cache_data
def get_context(df):
    return build_analytics_context(df)


@st.cache_data
def get_ai_insights(context):
    return generate_executive_insights(context)


def section_header(anchor_id, title, subtitle):
    st.markdown(f'<div id="{anchor_id}" class="section-anchor"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-wrapper">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def end_section():
    st.markdown('</div>', unsafe_allow_html=True)


def format_kpi_value(key, value):
    currency_symbol = st.session_state.get("currency_symbol", "$")

    if value is None:
        return "N/A"

    if "Revenue" in key or "Value" in key:
        return f"{currency_symbol}{value:,.2f}"

    if "Age" in key:
        return f"{value:.1f}"

    if isinstance(value, float):
        return f"{value:,.2f}"

    return f"{value:,}"


def render_kpi_card(label, value):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{format_kpi_value(label, value)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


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
    text = re.sub(r'\s+([,.!?;:])', r'\1', text)

    return text.strip()


def dict_to_dataframe(data_dict, value_col_name, top_n=None):
    if not data_dict:
        return pd.DataFrame()

    df = pd.DataFrame(list(data_dict.items()), columns=["Label", value_col_name])
    df[value_col_name] = pd.to_numeric(df[value_col_name], errors="coerce")
    df = df.dropna(subset=[value_col_name])
    df = df.sort_values(value_col_name, ascending=False)

    if top_n:
        df = df.head(top_n)

    return df


def render_bar_chart(chart_df, value_col_name):
    currency_symbol = st.session_state.get("currency_symbol", "$")

    chart = (
        alt.Chart(chart_df)
        .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
        .encode(
            x=alt.X("Label:N", sort="-y", title=None, axis=alt.Axis(labelAngle=-35, labelColor="#cbd5e1")),
            y=alt.Y(f"{value_col_name}:Q", title=f"{value_col_name} ({currency_symbol})", axis=alt.Axis(labelColor="#cbd5e1")),
            tooltip=[
                alt.Tooltip("Label:N", title="Segment"),
                alt.Tooltip(f"{value_col_name}:Q", title=value_col_name, format=",.2f")
            ]
        )
        .properties(height=420)
        .configure_view(strokeWidth=0)
        .configure_axis(gridColor="rgba(255,255,255,0.08)")
    )

    st.altair_chart(chart, use_container_width=True)


def render_line_chart(chart_df, value_col_name):
    currency_symbol = st.session_state.get("currency_symbol", "$")

    chart = (
        alt.Chart(chart_df)
        .mark_line(point=True)
        .encode(
            x=alt.X("Label:N", title=None, axis=alt.Axis(labelAngle=-35, labelColor="#cbd5e1")),
            y=alt.Y(f"{value_col_name}:Q", title=f"{value_col_name} ({currency_symbol})", axis=alt.Axis(labelColor="#cbd5e1")),
            tooltip=[
                alt.Tooltip("Label:N", title="Period"),
                alt.Tooltip(f"{value_col_name}:Q", title=value_col_name, format=",.2f")
            ]
        )
        .properties(height=420)
        .configure_view(strokeWidth=0)
        .configure_axis(gridColor="rgba(255,255,255,0.08)")
    )

    st.altair_chart(chart, use_container_width=True)


def render_metric_cards(chart_df, value_col_name, max_cards=8):
    if chart_df.empty:
        st.warning("No values are available for this section.")
        return

    display_df = chart_df.head(max_cards)
    cols = st.columns(min(len(display_df), 4))

    for i, row in display_df.reset_index(drop=True).iterrows():
        label = row["Label"]
        value = row[value_col_name]

        with cols[i % len(cols)]:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-card-label">{label}</div>
                    <div class="metric-card-value">{format_kpi_value(value_col_name, value)}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    if len(chart_df) > max_cards:
        st.caption(f"Showing top {max_cards} values. Switch to chart view for a wider comparison.")


def render_missing_section(title, message):
    st.markdown('<div class="story-block">', unsafe_allow_html=True)
    st.markdown(f'<div class="story-title">{title}</div>', unsafe_allow_html=True)
    st.info(message)
    st.markdown('</div>', unsafe_allow_html=True)


def render_cleaning_summary(summary):
    if not summary:
        return

    st.markdown("### Cleaning Summary")

    metric_cols = st.columns(4)
    metric_cols[0].metric("Original rows", f"{summary.get('original_row_count', 0):,}")
    metric_cols[1].metric("Cleaned rows", f"{summary.get('cleaned_row_count', 0):,}")
    metric_cols[2].metric("Duplicates removed", f"{summary.get('duplicate_rows_removed', 0):,}")
    metric_cols[3].metric(
        "Rows dropped",
        f"{summary.get('rows_dropped_due_to_missing_critical_fields', 0):,}",
        help="Rows dropped because mapped critical fields such as amount or date were missing after cleaning."
    )

    detail_cols = st.columns(3)
    detail_cols[0].info(
        "Numeric fields cleaned: "
        + (", ".join(summary.get("numeric_fields_cleaned", [])) or "None")
    )
    detail_cols[1].info(
        "Date fields parsed: "
        + (", ".join(summary.get("date_fields_parsed", [])) or "None")
    )
    detail_cols[2].info(
        f"Columns standardized: {summary.get('columns_standardized', 0):,}"
    )

    missing_values = summary.get("missing_values_after_cleaning", {})
    if missing_values:
        with st.expander("Remaining missing values after cleaning"):
            st.dataframe(
                pd.DataFrame(
                    missing_values.items(),
                    columns=["Field", "Missing Values"]
                ),
                use_container_width=True
            )


def render_dynamic_story_section(title, subtitle, chart_df, chart_type, what_text, implication_text, growth_text, note):
    st.markdown('<div class="story-block">', unsafe_allow_html=True)
    st.markdown(f'<div class="story-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="story-subtitle">{subtitle}</div>', unsafe_allow_html=True)

    if chart_df.empty:
        st.warning("This chart could not be generated because the required mapped columns are missing.")
    else:
        value_col_name = chart_df.columns[1]
        visual_mode = st.session_state.get("visual_display_mode", "charts")
        use_card_view = visual_mode == "cards" or len(chart_df) == 1

        if use_card_view:
            render_metric_cards(chart_df, value_col_name)
            if len(chart_df) == 1 and visual_mode == "charts":
                st.caption("Only one segment is available, so this section is shown as a KPI card.")
            else:
                st.caption("KPI card view highlights the leading values without forcing every section into a chart.")
        else:
            st.markdown('<div class="story-chart-shell">', unsafe_allow_html=True)

            if chart_type == "line":
                render_line_chart(chart_df, value_col_name)
            else:
                render_bar_chart(chart_df, value_col_name)

            st.markdown(f'<div class="chart-note">{note}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
            <div class="story-copy-box">
                <div class="copy-title">What this shows</div>
                <div class="copy-text">{what_text}</div>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
            <div class="story-copy-box">
                <div class="copy-title">Business implication</div>
                <div class="copy-text">{implication_text}</div>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
            <div class="story-copy-box">
                <div class="copy-title">Growth opportunity</div>
                <div class="copy-text">{growth_text}</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def build_suggested_prompts(context):
    rankings = context.get("rankings", {})
    trends = context.get("trends", {})
    top_summary = context.get("top_summary", {})

    prompts = []

    if top_summary:
        prompts.append("What are the top 3 business signals from this dataset?")

    if "category_revenue" in rankings:
        prompts.append("Which product category is driving the most revenue?")

    if "channel_revenue" in rankings:
        prompts.append("Which sales channel is performing best and why?")

    if "state_revenue" in rankings:
        prompts.append("Which region should the business focus on for growth?")

    if "monthly_revenue" in trends:
        prompts.append("What does the monthly revenue trend suggest?")

    prompts.append("What risks or weak spots should the business pay attention to?")
    prompts.append("Give me 3 practical recommendations to improve business performance.")

    return prompts[:6]


def answer_and_store(context, question):
    if not question or not question.strip():
        return

    with st.spinner("Analyzing business context and generating answer..."):
        answer = answer_business_question(context, question)
        st.session_state.chat_history.append(
            {"question": question, "answer": clean_response(answer)}
        )


st.markdown("""
<div class="hero-card">
    <div class="hero-title">AI Business Intelligence Copilot</div>
    <p class="hero-subtitle">
        Turn raw business datasets into cleaned analytics-ready data, KPI dashboards,
        AI-generated executive insights, and natural language business Q&A.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="top-nav">
    <a href="#data-source">Dataset</a>
    <a href="#overview">Overview</a>
    <a href="#visual-analytics">Visual Analytics</a>
    <a href="#ai-insights">AI Insights</a>
    <a href="#ask-copilot">Ask Copilot</a>
</div>
""", unsafe_allow_html=True)


if "active_df" not in st.session_state:
    st.session_state.active_df = None

if "active_source" not in st.session_state:
    st.session_state.active_source = "sample"

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "currency_symbol" not in st.session_state:
    st.session_state.currency_symbol = "$"

if "cleaning_summary" not in st.session_state:
    st.session_state.cleaning_summary = None

if "visual_display_mode" not in st.session_state:
    st.session_state.visual_display_mode = "charts"

if "copilot_question" not in st.session_state:
    st.session_state.copilot_question = ""


section_header(
    "data-source",
    "Dataset Configuration",
    "Upload one or more datasets. The system will detect currency and suggest column mappings automatically."
)

uploaded_files = st.file_uploader(
    "Upload one or more CSV / Excel files",
    type=["csv", "xlsx"],
    accept_multiple_files=True
)

use_sample_data = st.checkbox(
    "Use sample retail dataset",
    value=True if not uploaded_files else False
)

df = None

if use_sample_data:
    sample_path = PROJECT_ROOT / "sample_data" / "sample_retail_uncleaned.csv"

    if not sample_path.exists():
        st.error("Sample dataset is missing. Expected sample_data/sample_retail_uncleaned.csv.")
        st.stop()

    raw_df = pd.read_csv(sample_path)
    detected_currency = detect_currency(raw_df)
    suggested_mapping = suggest_column_mapping(raw_df)
    normalized_df = normalize_dataframe(raw_df, suggested_mapping)
    df, cleaning_summary = clean_data(normalized_df, return_summary=True)

    st.session_state.active_df = df
    st.session_state.active_source = "sample"
    st.session_state.currency_symbol = detected_currency
    st.session_state.cleaning_summary = cleaning_summary

    st.success("Using uncleaned sample retail dataset.")
    st.info(f"Detected currency: {detected_currency}")

    st.markdown("### Raw Sample Dataset Preview")
    st.dataframe(raw_df.head(), use_container_width=True)
    render_cleaning_summary(cleaning_summary)

    st.markdown("### Cleaned Sample Dataset Preview")
    st.dataframe(df.head(), use_container_width=True)

elif uploaded_files:
    try:
        raw_df = load_multiple_uploaded_files(uploaded_files)
    except Exception as e:
        st.error(f"Could not read uploaded file(s): {e}")
        st.stop()

    detected_currency = detect_currency(raw_df)
    st.session_state.currency_symbol = detected_currency

    st.markdown("### Combined Uploaded Dataset Preview")
    st.dataframe(raw_df.head(), use_container_width=True)

    if "source_file" in raw_df.columns:
        st.info(f"Files combined: {raw_df['source_file'].nunique()}")

    st.info(f"Detected currency: {detected_currency}")

    suggested_mapping = suggest_column_mapping(raw_df)

    st.markdown("## Smart Column Mapping")
    st.write(
        "The system has suggested possible column mappings based on your dataset. "
        "You can keep the suggestions or change them before processing."
    )

    uploaded_columns = raw_df.columns.tolist()
    mapping_dict = {}

    col1, col2 = st.columns(2)

    for i, (field, config) in enumerate(INTERNAL_FIELDS.items()):
        current_col = col1 if i % 2 == 0 else col2

        suggested_col = suggested_mapping.get(field, "-- Select Column --")
        options = ["-- Select Column --"] + uploaded_columns

        default_index = options.index(suggested_col) if suggested_col in options else 0

        with current_col:
            mapping_dict[field] = st.selectbox(
                f"{field} -> {config['label']}",
                options,
                index=default_index,
                key=f"mapping_{field}"
            )

    process_dataset = st.button("Clean and Generate Analytics")

    if process_dataset:
        normalized_df = normalize_dataframe(raw_df, mapping_dict)
        df, cleaning_summary = clean_data(normalized_df, return_summary=True)

        if df.empty:
            st.error(
                "The dataset could not be processed. Please check whether mapped fields such as amount or date contain usable values."
            )
            st.stop()

        st.session_state.active_df = df
        st.session_state.active_source = "uploaded"
        st.session_state.cleaning_summary = cleaning_summary
        st.session_state.chat_history = []
        st.session_state.copilot_question = ""

        st.success("Dataset successfully cleaned and standardized.")

    if st.session_state.active_source == "uploaded" and st.session_state.active_df is not None:
        df = st.session_state.active_df
        render_cleaning_summary(st.session_state.cleaning_summary)

        st.markdown("### Cleaned Dataset Preview")
        st.dataframe(df.head(), use_container_width=True)

        available_fields = list(df.columns)
        st.info(f"Available mapped fields: {', '.join(available_fields)}")

else:
    if st.session_state.active_df is not None:
        df = st.session_state.active_df

if df is None:
    st.warning("Please upload and process a dataset or use the sample dataset.")
    st.stop()

end_section()


try:
    kpis = get_kpis(df)
    context = get_context(df)
except Exception as e:
    st.error(f"Analytics pipeline failed: {e}")
    st.stop()


section_header(
    "overview",
    "Executive Overview",
    "A consolidated snapshot of available KPIs and top-performing business signals."
)

kpi_items = list(kpis.items())

if kpi_items:
    cols = st.columns(min(len(kpi_items), 5))

    for i, (key, value) in enumerate(kpi_items):
        with cols[i % len(cols)]:
            render_kpi_card(key, value)
else:
    st.warning("No KPIs could be generated from the mapped dataset.")

st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)

top_summary = context.get("top_summary", {})
missing_sections = context.get("missing_sections", [])

col_left, col_right = st.columns([1.35, 1])

with col_left:
    st.markdown('<div class="info-heading">Business Snapshot</div>', unsafe_allow_html=True)
    st.markdown("""
        <div class="small-muted">
            This dashboard analyzes the uploaded or sample dataset based on the fields available.
            If some columns are missing, the app still generates the insights it can and clearly skips unavailable sections.
        </div>
    """, unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="info-heading">Top Signals</div>', unsafe_allow_html=True)

    if top_summary:
        signal_html = '<div class="small-muted">'
        for key, value in top_summary.items():
            clean_key = key.replace("_", " ").title()
            signal_html += f'<strong style="color:white;">{clean_key}:</strong> {value}<br><br>'
        signal_html += '</div>'
        st.markdown(signal_html, unsafe_allow_html=True)
    else:
        st.info("Top signals could not be generated because the mapped dataset has limited analytical fields.")

if missing_sections:
    with st.expander("Missing or skipped analysis sections"):
        for msg in missing_sections:
            st.write(f"- {msg}")

end_section()


section_header(
    "visual-analytics",
    "Visual Analytics",
    "A guided analytics story that reveals performance one insight at a time based on available data."
)

rankings = context.get("rankings", {})
trends = context.get("trends", {})

toggle_label = (
    "Switch Visuals to KPI Cards"
    if st.session_state.visual_display_mode == "charts"
    else "Switch Visuals to Charts"
)

if st.button(toggle_label, key="toggle_visual_display"):
    st.session_state.visual_display_mode = (
        "cards"
        if st.session_state.visual_display_mode == "charts"
        else "charts"
    )
    st.rerun()

st.caption(
    "Current visual mode: "
    + ("KPI cards" if st.session_state.visual_display_mode == "cards" else "charts")
)

if "category_revenue" in rankings:
    category_df = dict_to_dataframe(rankings["category_revenue"], "Revenue", top_n=10)
    render_dynamic_story_section(
        title="Revenue by Category",
        subtitle="Compare the top product categories contributing to revenue.",
        chart_df=category_df,
        chart_type="bar",
        what_text="This chart shows the top revenue-generating product categories.",
        implication_text="The leading categories show where the business currently has the strongest demand.",
        growth_text="The business can grow by increasing focus on top-performing categories and improving underperforming categories through pricing, bundling, or targeted promotions.",
        note="Showing top 10 categories by revenue for readability."
    )
else:
    render_missing_section("Revenue by Category", "Category analysis could not be generated because category or amount data was not mapped.")

if "channel_revenue" in rankings:
    channel_df = dict_to_dataframe(rankings["channel_revenue"], "Revenue", top_n=10)
    render_dynamic_story_section(
        title="Revenue by Channel",
        subtitle="Measure how each sales channel contributes to business performance.",
        chart_df=channel_df,
        chart_type="bar",
        what_text="This chart shows which sales channels contribute the most revenue.",
        implication_text="Channel concentration may indicate dependency on one platform, while weaker channels may need conversion or reach improvements.",
        growth_text="The business can grow by investing in high-performing channels and optimizing weaker channels through pricing, campaigns, and customer experience.",
        note="Showing top 10 channels by revenue for readability."
    )
else:
    render_missing_section("Revenue by Channel", "Channel analysis could not be generated because channel or amount data was not mapped.")

if "state_revenue" in rankings:
    state_df = dict_to_dataframe(rankings["state_revenue"], "Revenue", top_n=10)
    render_dynamic_story_section(
        title="Revenue by State / Region",
        subtitle="Understand which regions are driving the strongest revenue contribution.",
        chart_df=state_df,
        chart_type="bar",
        what_text="This chart shows the top states or regions by revenue.",
        implication_text="If a few regions dominate revenue, the business may have expansion opportunities in underperforming markets.",
        growth_text="The business can grow by replicating successful regional strategies in weaker states and improving local marketing or fulfillment reach.",
        note="Showing top 10 states or regions by revenue for readability."
    )
else:
    render_missing_section("Revenue by State / Region", "Geography analysis could not be generated because state or amount data was not mapped.")

if "monthly_revenue" in trends:
    trend_df = dict_to_dataframe(trends["monthly_revenue"], "Revenue")
    render_dynamic_story_section(
        title="Monthly Revenue Trend",
        subtitle="Track revenue movement over time and identify seasonality, peaks, and dips.",
        chart_df=trend_df,
        chart_type="line",
        what_text="This trend shows how revenue changes over time.",
        implication_text="Repeated peaks and dips may reflect seasonality, campaign impact, or operational issues.",
        growth_text="The business can grow by planning campaigns before high-performing months and running retention initiatives during slower periods.",
        note="Monthly trend is shown across all available periods."
    )
else:
    render_missing_section("Monthly Revenue Trend", "Time trend analysis could not be generated because date or amount data was not mapped.")

end_section()


section_header(
    "ai-insights",
    "AI Insights",
    "AI-generated executive insights based on the currently available analytics context."
)

with st.spinner("Generating executive AI insights..."):
    insights = get_ai_insights(context)

st.markdown(
    f"""
    <div class="insights-hero">
        <div class="insights-hero-title">Executive Summary</div>
        <div class="insights-hero-text">{insights.get("executive_summary", "No executive summary available.")}</div>
    </div>
    """,
    unsafe_allow_html=True
)

insight_col1, insight_col2, insight_col3 = st.columns(3)

with insight_col1:
    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-card-title">Performance Focus</div>
            <div class="insight-card-text">{insights.get("performance_focus", "No performance focus available.")}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with insight_col2:
    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-card-title">Risk Signal</div>
            <div class="insight-card-text">{insights.get("risk_signal", "No risk signal available.")}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with insight_col3:
    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-card-title">Recommended Action</div>
            <div class="insight-card-text">{insights.get("recommended_action", "No recommended action available.")}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

if missing_sections:
    st.warning("Some insights may be limited because certain mapped fields were missing.")

end_section()


section_header(
    "ask-copilot",
    "Ask Copilot",
    "Ask performance, trend, category, channel, or geography-based business questions."
)

st.markdown(
    """
    <div class="prompt-help">
        Not sure what to ask? Start with one of the suggested questions below, or type your own business question.
    </div>
    """,
    unsafe_allow_html=True
)

suggested_prompts = build_suggested_prompts(context)
prompt_cols = st.columns(2)

for i, prompt in enumerate(suggested_prompts):
    with prompt_cols[i % 2]:
        if st.button(prompt, key=f"suggested_prompt_{i}"):
            st.session_state.copilot_question = prompt
            answer_and_store(context, prompt)

with st.form(key="copilot_form"):
    user_question = st.text_input(
        "Your business question",
        key="copilot_question",
        placeholder="Example: Which sales channel is performing poorly, and what could be the business implication?"
    )

    col_a, col_b = st.columns([1, 5])
    ask_clicked = col_a.form_submit_button("Ask Copilot")
    clear_clicked = col_b.form_submit_button("Clear Chat")

if clear_clicked:
    st.session_state.chat_history = []
    st.session_state.copilot_question = ""

if ask_clicked:
    if user_question.strip():
        try:
            answer_and_store(context, user_question)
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
