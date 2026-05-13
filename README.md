# AI Business Intelligence Copilot

An AI-powered Business Intelligence platform built using Python, Streamlit, and OpenAI that transforms raw business datasets into interactive dashboards, executive insights, and conversational analytics.

The platform supports flexible dataset uploads, dynamic schema mapping, AI-generated business recommendations, and natural language business Q&A through an integrated AI Copilot.

---

# Project Overview

Traditional dashboards only visualize data.

This project goes beyond static BI reporting by combining:
- Business analytics
- AI-generated insights
- Conversational business intelligence
- Dynamic storytelling
- Flexible multi-dataset ingestion

The application enables users to:
- Upload business datasets
- Automatically map columns
- Generate KPIs and charts
- Receive AI-generated executive insights
- Ask business questions using natural language

---

# Key Features

## AI Business Copilot
- Ask business questions in natural language
- Conversational analytics powered by OpenAI
- Dynamic business recommendations

## Flexible Dataset Upload
- Upload CSV and Excel files
- Supports multiple datasets
- Automatic dataset merging

## Smart Column Mapping
- Automatic schema detection
- Flexible field mapping
- Works even with missing columns

## Dynamic KPI Dashboard
- Revenue analytics
- Sales trends
- Regional analysis
- Channel performance
- Category performance

## AI Executive Insights
- Executive summaries
- Risk analysis
- Growth opportunities
- Strategic recommendations

## Interactive Visual Analytics
- Business storytelling dashboards
- Dynamic charts
- Guided insights beneath every visualization

## Production-Style UI/UX
- Apple-inspired clean dashboard experience
- Smooth section navigation
- Modern analytics layout

---

# Tech Stack

## Frontend
- Streamlit

## Backend
- Python

## Data & Analytics
- Pandas
- NumPy
- Altair

## AI Layer
- OpenAI API

## Environment & Deployment
- Python-dotenv
- GitHub
- Streamlit Cloud

---

# Folder Structure

```text
AI-Business-Intelligence-Copilot/
│
├── app/
│   └── main.py
│
├── data/
│   └── processed/
│
├── src/
│   ├── analytics/
│   ├── ingestion/
│   └── llm/
│
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

---

# How to Run the Project

## Clone Repository

```bash
git clone <your-repository-url>
```

## Create Virtual Environment

```bash
python -m venv venv
```

## Activate Environment

### Windows

```bash
venv\Scripts\activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Add OpenAI API Key

Create a `.env` file:

```env
OPENAI_API_KEY=your_api_key_here
```

## Run Streamlit Application

```bash
streamlit run app/main.py
```

---

# Supported Analytics

The platform dynamically generates analytics based on available dataset columns.

Examples include:
- Revenue trends
- Product category performance
- Sales channel analysis
- Geographic analysis
- Customer metrics
- Order analysis

If certain columns are missing, the system gracefully skips unavailable analytics instead of failing.

---

# Example Business Questions

- Which category generates the highest revenue?
- Which sales channel performs best?
- What are the top business signals?
- Which region should the business focus on?
- What risks should the business monitor?
- Give me growth recommendations based on this dataset.

---

# Future Improvements

- Real-time analytics
- Authentication system
- PDF export
- SQL database integration
- Vector database + RAG
- ERP integrations
- Agentic AI workflows
- Forecasting models

---

# Deployment

This project is deployment-ready using Streamlit Cloud.

---

# Author

Mohit Kalicharan Ranganath

Master's in Engineering in Engineering Management  
Stevens Institute of Technology

Focused on:
- AI Applications
- Business Intelligence
- Product Development
- Data Analytics
- Intelligent Decision Systems
