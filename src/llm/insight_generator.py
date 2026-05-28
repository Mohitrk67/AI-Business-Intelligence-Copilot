import json
import os
import time
from typing import Any, Dict

from dotenv import load_dotenv


load_dotenv()

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def _get_openai_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    try:
        from openai import OpenAI
    except ImportError:
        return None

    return OpenAI(api_key=api_key)


def _fallback_insights(context: Dict[str, Any]) -> Dict[str, str]:
    top_summary = context.get("top_summary", {})
    missing_sections = context.get("missing_sections", [])

    summary_parts = []

    if top_summary.get("top_category"):
        summary_parts.append(f"The strongest product category is {top_summary['top_category']}.")

    if top_summary.get("top_channel"):
        summary_parts.append(f"The leading sales channel is {top_summary['top_channel']}.")

    if top_summary.get("top_state"):
        summary_parts.append(f"The top-performing region is {top_summary['top_state']}.")

    if top_summary.get("best_revenue_month"):
        summary_parts.append(f"The best revenue month is {top_summary['best_revenue_month']}.")

    if not summary_parts:
        summary_parts.append(
            "The dataset was processed, but only limited insights could be generated because key analytical fields were missing."
        )

    missing_note = ""
    if missing_sections:
        missing_note = (
            " Some insights were skipped because the dataset did not include all fields required for those analyses."
        )

    return {
        "executive_summary": " ".join(summary_parts) + missing_note,
        "performance_focus": (
            "Focus on the strongest available category, channel, and region signals because they show where the business is currently performing best."
        ),
        "risk_signal": (
            "If revenue is concentrated in only a few categories, channels, or regions, the business may face dependency risk."
        ),
        "recommended_action": (
            "Use the strongest segments as benchmarks, improve weaker segments through targeted campaigns, and continue monitoring missing data fields for deeper analysis."
        )
    }


def _compact_context(context: Dict[str, Any]) -> str:
    compact = {
        "kpis": context.get("kpis", {}),
        "top_summary": context.get("top_summary", {}),
        "rankings": context.get("rankings", {}),
        "trends": context.get("trends", {}),
        "missing_sections": context.get("missing_sections", []),
        "available_fields": context.get("available_fields", []),
    }

    return json.dumps(compact, indent=2, default=str)[:9000]


def _build_prompt(context: Dict[str, Any]) -> str:
    context_text = _compact_context(context)

    return f"""
You are an AI Business Intelligence analyst.

Analyze the following business analytics context and generate polished executive insights.

Business Analytics Context:
{context_text}

Return your answer strictly as valid JSON with this exact structure:

{{
  "executive_summary": "2 to 4 sentence executive summary of the dataset performance.",
  "performance_focus": "1 to 2 sentences explaining where the business is performing best.",
  "risk_signal": "1 to 2 sentences explaining risks, concentration, weak spots, or missing data limitations.",
  "recommended_action": "2 to 3 practical business actions the company should take next."
}}

Rules:
- Do not use markdown.
- Do not use bullet points.
- Do not invent facts not present in the context.
- If some sections are missing, mention that the insight is limited by missing mapped fields.
- Keep the tone professional, concise, and executive-friendly.
""".strip()


def generate_executive_insights(context: Dict[str, Any]) -> Dict[str, str]:
    client = _get_openai_client()

    if client is None:
        return _fallback_insights(context)

    prompt = _build_prompt(context)

    last_error = None

    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You generate concise executive business insights from analytics context."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.2,
                max_tokens=500,
            )

            content = response.choices[0].message.content.strip()

            try:
                parsed = json.loads(content)
                return {
                    "executive_summary": parsed.get("executive_summary", ""),
                    "performance_focus": parsed.get("performance_focus", ""),
                    "risk_signal": parsed.get("risk_signal", ""),
                    "recommended_action": parsed.get("recommended_action", ""),
                }
            except Exception:
                fallback = _fallback_insights(context)
                fallback["executive_summary"] = content
                return fallback

        except Exception as exc:
            last_error = exc
            time.sleep(1.2 * (attempt + 1))

    fallback = _fallback_insights(context)
    fallback["risk_signal"] = (
        f"AI insight generation could not be completed because of a temporary issue. Fallback insights are shown instead. Error: {last_error}"
    )
    return fallback
