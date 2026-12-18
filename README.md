# AI Workforce

Streamlit app that runs a small AI team for a technology consulting company. You submit a customer request, and a LangGraph workflow qualifies the need, builds a commercial opportunity, estimates delivery effort, and prices a quotation. A person reviews that quotation before Word and PDF documents are generated.

MVP version 1.0.

## What it does

1. **Customer Service** reads the request and extracts a structured need (company, employees, service category, gaps).
2. **Customer Simulator** fills missing details for up to two clarification rounds, using the profile you entered in the form.
3. **Sales** turns the qualified request into an opportunity: pain points, recommended services, assumptions, and a next step. It does not set prices.
4. **Finance** estimates hours by role. Pricing is calculated in code from fixed hourly rates, a 35% target margin, and 23% VAT.
5. **Human Approval** records an approve or reject decision in SQLite. Documents are generated only after an approved record matches the current session.
6. **Quotations** shows the price breakdown and, once approved, writes a `.docx` and a `.pdf` under `generated_quotations/`.

The Dashboard shows counts from SQLite (customers, tasks, quotations, pending tasks) and the latest workflow result in the current session. Task Manager and CRM are placeholders for later milestones.

## Requirements

- Python 3.13 (developed against 3.13)
- An [OpenRouter](https://openrouter.ai/) API key

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install reportlab
```

`reportlab` is used for PDF quotations and is not listed in `requirements.txt`.

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_key_here
OPENROUTER_MODEL=qwen/qwen3-30b-a3b-instruct-2507
```

`OPENROUTER_MODEL` is optional. If you omit it, the app uses `qwen/qwen3-30b-a3b-instruct-2507`.

## Run

```powershell
streamlit run app.py
```

Open the local URL Streamlit prints (usually `http://localhost:8501`).

Typical path in the UI:

1. **AI Workforce** — submit a customer request (the form is prefilled with a sample recruitment brief).
2. **Human Approval** — review the opportunity and quote, then approve or reject.
3. **Quotations** — if approved, generate and download the Word and PDF files.
4. **Dashboard** — check the latest run and database counts.

## Project layout

```text
app.py                          Streamlit UI
agents/                         Customer service, simulator, sales, finance
workflows/customer_intake_workflow.py   LangGraph intake graph
schemas/                        Pydantic models for agent JSON
tools/pricing_tools.py          Rates, margin, VAT, line items
services/                       OpenRouter client, approvals, documents, theme
database/db.py                  SQLite schema and dashboard counts
data/workforce.db               Local database (created on startup)
generated_quotations/           Approved Word and PDF files
tests/                          Example scripts that call the live model
```

## Pricing defaults

Defined in `tools/pricing_tools.py`:

| Role | Hourly rate |
| --- | ---: |
| Project Manager | €75 |
| Business Analyst | €70 |
| AI Consultant | €90 |
| AI Engineer | €85 |
| QA Engineer | €65 |

Target margin is 35%. VAT is 23%. The finance agent estimates hours only; it does not invent rates or totals.

## Data

SQLite lives at `data/workforce.db`. Tables:

- `customers`, `tasks`, `quotations`, `agent_activity` — created by `database/db.py`
- `quotation_approvals` — created when an approval is saved

Workflow results shown in the UI are held in the Streamlit session. They are not written back into those CRM tables yet.

## Scripts

`tests/test_finance_agent.py` and `tests/test_customer_workflow.py` are runnable examples that call OpenRouter. They need the same `.env` as the app.

```powershell
python tests/test_finance_agent.py
```

## Stack

Streamlit, LangGraph, Pydantic, the OpenAI SDK pointed at OpenRouter, python-docx, ReportLab, and SQLite.
