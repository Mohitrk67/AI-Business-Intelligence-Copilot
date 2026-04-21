import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from src.llm.analytics_context import build_analytics_context
from src.analytics.kpi_engine import load_data


# Load API key from project root .env
dotenv_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=dotenv_path, override=True)

openai_api_key = os.getenv("OPENAI_API_KEY")
openai_client = OpenAI(api_key=openai_api_key)


def generate_insights(context):
    prompt = f"""
You are a senior Business Intelligence Analyst preparing a short executive summary for business stakeholders.

Based on the analytics context below, write a professional and concise business summary.

Analytics Context:
{context}

Instructions:
- Write in clear, polished, business-friendly language
- Do not repeat raw dictionary formatting
- Organize the response into 3 short sections:
  1. Executive Summary
  2. Key Business Drivers
  3. Strategic Observation
- Mention the top-performing category, channel, state, city, and best month
- Mention important KPIs such as total revenue, total orders, and average order value
- Keep the response concise and insightful
- Make it sound like a real BI report, not a chatbot response
"""

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a senior Business Intelligence Analyst."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )

    if response.choices and response.choices[0].message.content:
        return response.choices[0].message.content.strip()

    return "No response generated."


def save_insights_to_file(insights, output_path):
    with open(output_path, "w", encoding="utf-8") as file:
        file.write(insights)


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    context = build_analytics_context(df)
    insights = generate_insights(context)

    print("\nAI GENERATED INSIGHTS\n")
    print(insights)

    output_path = "outputs/ai_generated_insights.txt"
    save_insights_to_file(insights, output_path)

    print(f"\nInsights saved to {output_path}")