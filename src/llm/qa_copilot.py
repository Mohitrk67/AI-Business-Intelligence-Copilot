import json
import os
import time
from functools import lru_cache
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv


# -----------------------------
# LOAD ENV
# -----------------------------
load_dotenv()


# -----------------------------
# CONFIG
# -----------------------------
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


# -----------------------------
# SAFE HELPERS
# -----------------------------
def _safe_get(dct: Dict[str, Any], keys: List[str], default: Any = "N/A") -> Any:
    current = dct
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return default
    return current


def _truncate_text(text: str, max_chars: int = 5000) -> str:
    if not text:
        return ""
    text = str(text).strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "..."


def _normalize_question(question: str) -> str:
    return " ".join(question.strip().lower().split())


def _get_openai_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    try:
        from openai import OpenAI
    except ImportError:
        return None

    return OpenAI(api_key=api_key)


# -----------------------------
# CONTEXT COMPRESSION
# -----------------------------
@lru_cache(maxsize=8)
def _build_context_prompt(context_json: str) -> str:
    context = json.loads(context_json)

    top_category = _safe_get(context, ["top_summary", "top_category"])
    top_channel = _safe_get(context, ["top_summary", "top_channel"])
    top_state = _safe_get(context, ["top_summary", "top_state"])
    best_month = _safe_get(context, ["top_summary", "best_revenue_month"])

    total_orders = _safe_get(context, ["kpis", "Total Orders"])
    total_revenue = _safe_get(context, ["kpis", "Total Revenue"])
    total_qty = _safe_get(context, ["kpis", "Total Quantity Sold"])
    avg_order_value = _safe_get(context, ["kpis", "Average Order Value"])
    avg_customer_age = _safe_get(context, ["kpis", "Average Customer Age"])

    category_summary = _truncate_text(_safe_get(context, ["category_summary"], ""))
    channel_summary = _truncate_text(_safe_get(context, ["channel_summary"], ""))
    geography_summary = _truncate_text(_safe_get(context, ["geography_summary"], ""))
    time_summary = _truncate_text(_safe_get(context, ["time_summary"], ""))
    overall_summary = _truncate_text(_safe_get(context, ["overall_summary"], ""))

    prompt_block = f"""
BUSINESS DATA CONTEXT

Core KPIs
- Total Orders: {total_orders}
- Total Revenue: {total_revenue}
- Total Quantity Sold: {total_qty}
- Average Order Value: {avg_order_value}
- Average Customer Age: {avg_customer_age}

Top Signals
- Top Category: {top_category}
- Top Channel: {top_channel}
- Top State: {top_state}
- Best Revenue Month: {best_month}

Overall Summary
{overall_summary}

Category Summary
{category_summary}

Channel Summary
{channel_summary}

Geography Summary
{geography_summary}

Time Summary
{time_summary}
""".strip()

    return prompt_block


def _serialize_context(context: Dict[str, Any]) -> str:
    return json.dumps(context, sort_keys=True, default=str)


# -----------------------------
# LIGHTWEIGHT HEURISTIC ROUTER
# -----------------------------
def _heuristic_answer(context: Dict[str, Any], question: str) -> Optional[str]:
    q = _normalize_question(question)

    top_category = _safe_get(context, ["top_summary", "top_category"])
    top_channel = _safe_get(context, ["top_summary", "top_channel"])
    top_state = _safe_get(context, ["top_summary", "top_state"])
    best_month = _safe_get(context, ["top_summary", "best_revenue_month"])

    if "top 3 business signals" in q:
        return (
            f"The top business signals in this dataset are the leading product category, the strongest sales channel, "
            f"and the highest-performing geography. Based on the analytics, the top category is {top_category}, "
            f"the top channel is {top_channel}, and the top state is {top_state}. These signals show where the business "
            f"is currently strongest and can help guide investment, expansion, and optimization decisions."
        )

    if "top category" in q or "which category generated the highest revenue" in q:
        return (
            f"The highest-performing category in the current analytics context is {top_category}. "
            f"This suggests that the category is contributing strongly to revenue and may be a good candidate for "
            f"deeper inventory support, targeted promotions, or cross-sell strategies."
        )

    if "top channel" in q or "which sales channel is performing the best" in q:
        return (
            f"The strongest-performing sales channel in the current dataset is {top_channel}. "
            f"This indicates that the channel is playing a major role in revenue generation and may deserve continued "
            f"investment in marketing, customer experience, and conversion optimization."
        )

    if "top state" in q or "which state is contributing the highest revenue" in q:
        return (
            f"The top-performing state in the current analytics context is {top_state}. "
            f"This suggests that the market already has strong traction there, and the business may benefit from "
            f"replicating similar strategies in weaker regions."
        )

    if "best revenue month" in q or "which month performed the best" in q:
        return (
            f"The best revenue month identified in the current dataset is {best_month}. "
            f"This is useful for campaign timing, inventory planning, and understanding seasonal demand patterns."
        )

    return None


# -----------------------------
# PROMPT BUILDING
# -----------------------------
def _build_messages(context_prompt: str, user_question: str) -> List[Dict[str, str]]:
    system_prompt = """
You are an AI Business Intelligence Copilot helping users interpret retail and sales analytics.

Your role:
- Answer business questions clearly and directly.
- Use the provided business data context only.
- Be concise, professional, and natural.
- Sound like a smart business analyst, not a report generator.

Important response rules:
- Do not use headings such as Direct Answer, Evidence from Data, or Business Implication.
- Do not use bullet points unless the question explicitly asks for a list.
- Do not use markdown bold formatting.
- Do not put names like states, channels, or categories inside quotation marks.
- Do not invent facts that are not supported by the provided context.
- If the context is insufficient, say so honestly and provide the best grounded interpretation possible.
- Prefer one strong paragraph, or two short paragraphs if needed.
- End with a practical business implication or recommended action whenever appropriate.

If the user asks about underperformance, risks, or growth:
- Explain what the signal likely means.
- Mention what the business could improve next.
""".strip()

    user_prompt = f"""
Use the business data context below to answer the user's question.

{context_prompt}

User question:
{user_question}
""".strip()

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


# -----------------------------
# OPENAI CALL
# -----------------------------
def _call_openai(messages: List[Dict[str, str]]) -> str:
    client = _get_openai_client()
    if client is None:
        return (
            "The Copilot is not connected right now because the OPENAI_API_KEY is missing. "
            "Please add your API key to the .env file and restart the Streamlit app."
        )

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=messages,
        temperature=0.2,
        max_tokens=280,
    )

    content = response.choices[0].message.content
    return content.strip() if content else "I could not generate a response from the available business context."


# -----------------------------
# PUBLIC FUNCTION
# -----------------------------
def answer_business_question(context: Dict[str, Any], user_question: str) -> str:
    if not user_question or not user_question.strip():
        return "Please enter a business question."

    quick_answer = _heuristic_answer(context, user_question)
    if quick_answer:
        return quick_answer

    context_json = _serialize_context(context)
    context_prompt = _build_context_prompt(context_json)
    messages = _build_messages(context_prompt, user_question)

    last_error = None
    for attempt in range(2):
        try:
            return _call_openai(messages)
        except Exception as exc:
            last_error = exc
            time.sleep(1.2 * (attempt + 1))

    return (
        "I was unable to generate a response at the moment due to a temporary issue. "
        f"Last error: {last_error}"
    )
