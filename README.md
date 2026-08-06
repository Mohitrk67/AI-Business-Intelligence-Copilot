# AI Business Intelligence Copilot
AI Business Intelligence Copilot is a Streamlit application that accepts CSV and Excel files, supports data cleaning and heuristic schema mapping, generates KPI dashboards and visual analysis, and provides context-based executive insights and business Q&A.
The application is designed for tabular retail and business datasets that follow supported fields such as revenue, category, channel, geography, date, order quantity, and customer type.

## Business Problem

Business teams often work with spreadsheets containing inconsistent column names, blank values, mixed date formats, currency symbols, duplicate rows, and fields that do not directly match reporting requirements.

Most dashboards assume that the data has already been cleaned and structured. This project demonstrates a guided analytics workflow that helps users prepare supported tabular data before generating KPIs, charts, executive insights, and business Q&A.

## Application Workflow

1. Upload one or more CSV or Excel files.
2. Preview the uploaded data.
3. Detect the likely currency.
4. Suggest mappings between uploaded columns and the internal analytics schema.
5. Review and confirm the suggested mappings.
6. Clean and normalize the mapped fields.
7. Generate KPI cards, charts, executive insights, and business Q&A.

## What the App Does

- Accepts CSV and Excel uploads, including multiple files.
- Previews uploaded data before processing.
- Detects currency from currency and amount-like fields.
- Suggests heuristic mappings from uploaded columns to a supported internal schema.
- Allows the user to review and confirm mappings.
- Cleans mapped data and prepares it for analysis.
- Generates KPI cards and visual analytics for available supported fields.
- Produces executive insights using the OpenAI API when a valid API key is available.
- Supports context-based business Q&A.
- Skips unsupported analytics sections when required fields are unavailable.

## Data Cleaning And Schema Mapping Workflow

The intended workflow is:

```text
Upload raw dataset
-> Preview raw dataset
-> Detect currency
-> Suggest column mappings
-> User confirms mappings
-> Clean and normalize data
-> Preview cleaned dataset
-> Generate dashboards and AI insights
```

The cleaner supports:

- Column name standardization.
- Duplicate row removal.
- Whitespace trimming for text fields.
- Conversion of blank values such as `NA`, `N/A`, `null`, and `None` into missing values.
- Numeric cleanup for values with commas, currency symbols, and extra text.
- Flexible date parsing.
- Safe handling of missing values.
- A cleaning summary for Streamlit, including row counts, duplicate rows removed, fields cleaned, dates parsed, and rows dropped because critical fields were missing.

## Internal Analytics Schema

The app maps uploaded columns into these internal fields when available:

```text
amount, category, channel, ship_state, date, order_id, qty, ship_city, age, b2b
```

Not every dataset needs every field. The analytics layer uses whatever fields are available and reports skipped sections when required fields are missing.

## Key Features

- AI-powered BI and decision-support workflow.
- Upload-first analytics instead of a fixed dashboard-only demo.
- Heuristic schema mapping with user review and confirmation.
- KPI dashboard with revenue, order, quantity, age, and B2B metrics when available.
- Category, channel, geography, and time-based visual analytics.
- AI-generated executive summary, risk signal, performance focus, and recommended action.
- Natural language business Q&A Copilot.
- Sample uncleaned retail dataset for demonstration.
- Streamlit Cloud-ready structure with relative paths.

## Tech Stack

- Python
- Streamlit
- Pandas
- Altair
- OpenAI API
- python-dotenv
- openpyxl

## Folder Structure

```text
AI-Business-Intelligence-Copilot/
├── app/
│   └── main.py
├── sample_data/
│   ├── sample_retail_uncleaned.csv
│   └── sample_retail_cleaned.csv
├── src/
│   ├── analytics/
│   ├── ingestion/
│   ├── llm/
│   ├── preprocessing/
│   └── visualization/
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## How To Run Locally

Clone the repository:

```bash
git clone https://github.com/Mohitrk67/AI-Business-Intelligence-Copilot.git
cd AI-Business-Intelligence-Copilot
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a local `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

Run the app:

```bash
streamlit run app/main.py
```

The app still works without an OpenAI API key, but AI insight generation and full Q&A responses will be limited to fallback behavior.

## Using The Sample Dataset

The app includes `sample_data/sample_retail_uncleaned.csv`, which contains intentionally messy retail data such as mixed date formats, currency text, duplicate rows, missing values, and inconsistent business-customer labels.

In the Streamlit app, select **Use sample retail dataset** to see the cleaning workflow:

```text
Raw sample preview -> cleaning summary -> cleaned sample preview -> analytics dashboard
```

`sample_data/sample_retail_cleaned.csv` is included as a reference output only. The app uses the uncleaned sample file to demonstrate the pipeline.

## Streamlit Cloud Deployment Notes

For Streamlit Cloud:

- Keep paths relative to the project root.
- Add `OPENAI_API_KEY` in Streamlit secrets.
- Do not upload `.env`, virtual environments, cache folders, or generated outputs.
- Make sure `requirements.txt` stays small and contains only app dependencies.

Example Streamlit secrets value:

```toml
OPENAI_API_KEY = "your_openai_api_key_here"
```

## Screenshots

Add screenshots here after running the app:

- Raw dataset upload and mapping screen.
- Cleaning summary.
- KPI dashboard.
- Visual analytics section.
- AI insights section.
- Ask Copilot section.

## Example Business Questions

- Which category generates the highest revenue?
- Which sales channel performs best?
- Which region should the business focus on?
- What does the monthly revenue trend suggest?
- What risks or weak spots should the business monitor?
- Give me three recommendations to improve business performance.

## Limitations

- The app currently focuses on tabular business datasets and does not support database connections.
- Schema mapping is heuristic-based and should be reviewed by the user before processing.
- AI responses depend on the quality of the mapped fields and available analytics context.
- Forecasting, anomaly detection, and optimization models are not yet implemented.
- Very large datasets may need additional performance optimization.

## Future Improvements

- Supply chain-specific KPI templates such as fill rate, lead time, returns, late shipments, and inventory turnover.
- Forecasting for sales, demand, and inventory planning.
- SQL database integration.
- Automated data quality scoring.
- Exportable PDF or PowerPoint executive reports.
- More advanced schema matching with embeddings.
- Role-based dashboards for operations, finance, and supply chain teams.

## Author

**Mohit Kalicharan Ranganath**

Management Trainee – Data Engineer at Deloitte India  
M.Eng. in Engineering Management, Stevens Institute of Technology

Focused on data analytics, business intelligence, operations analytics, supply chain analytics, and practical data-engineering applications.