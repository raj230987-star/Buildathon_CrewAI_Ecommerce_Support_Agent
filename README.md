# ShopSphere – CrewAI E-commerce Support Agent

An AI-powered e-commerce customer support portal built with CrewAI, FastAPI, Streamlit, OpenAI and FAISS. This buildathon project demonstrates multi-agent coordination, retrieval-augmented generation (RAG), customer-specific data access and support workflows using fictional demo data.

## Architecture

```mermaid
flowchart TD
    UI[Streamlit Customer Portal] --> API[FastAPI Backend]
    API --> M[CrewAI Managing Agent]
    M --> O[Order Agent]
    M --> S[Support Agent]
    O --> X[Excel Orders and Cart]
    S --> F[FAISS FAQ RAG]
    S --> G[Gmail Escalation - Dry Run]
    O --> R[Reply Editor]
    S --> R
    R --> API
    API --> UI
```

## Features

- Customer dashboard, product catalogue, shopping cart and order tracking
- Returns and refunds, support tickets, FAQ help centre and customer profile
- CrewAI text assistant with voice transcription and customer-specific chat history
- Managing Agent routes requests to Order Agent, Support Agent or both
- Admin dashboard with status charts and ticket/return management
- Excel-backed demo records, FAQ retrieval and dry-run email escalation

## Setup (Windows CMD)

Python 3.13 was used during development.

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Configure your own OpenAI API key in `.env`. Keep `EMAIL_MODE=dry_run`. Never commit credentials. Initialize the mutable demo databases and build the FAQ index:

```cmd
python init_database.py
python build_faiss.py
```

Start the backend:

```cmd
python -m uvicorn app.api:app --host 127.0.0.1 --port 8000
```

In a second terminal with the virtual environment activated:

```cmd
python -m streamlit run streamlit_app.py
```

Open http://127.0.0.1:8501. The backend documentation is at http://127.0.0.1:8000/docs.

## Example queries

Select demo customer `CUST-004`:

- Track my order ORD-1004.
- Show my shopping cart.
- What is your return policy?
- Track my order and explain the warranty policy.

## Testing

With the backend running:

```cmd
python final_testing.py
```

The final local run recorded **14 passed, 0 failed**. See [final_test_report.txt](final_test_report.txt). The checks cover Python syntax, all 11 frontend renderers, Excel integrity, health, customer and product data, order/cart/ticket/return ownership, FAQ retrieval and three AI routing cases. Browser interactions, microphone/transcription, status mutations and email escalation are manual checks. Live email and payments were not tested. Demo record counts may differ after fresh initialization.

### Gmail Integration Testing

- Gmail SMTP authentication: Passed
- Dry-run email simulation: Passed
- Live email transmission: Passed
- Actual email receipt: Confirmed
- Automated integration tests: 14/14 Passed

## Project structure

```text
agents/           CrewAI agents and orchestration
app/              FastAPI backend
frontend/         Streamlit views, components and API client
tools/            Database, FAQ and support tools
data/             Demo datasets and FAQ documents
screenshots/      Application screenshots
.streamlit/       Streamlit theme and configuration
streamlit_app.py  Portal entry point
init_database.py  Demo database initialization
build_faiss.py    FAQ vector index creation
final_testing.py  Consolidated integration checks
requirements.txt  Python dependencies
.env.example      Environment configuration template
```

## Limitations

This is a local demonstration, not a production commerce system. It does not implement secure authentication, role-based access, checkout or real payments. Admin status changes do not transfer money. Do not expose the application publicly. Chat history is displayed per customer but each AI request is routed independently. AI and transcription calls may incur API charges. Mutable databases and generated indexes are excluded from Git and should be initialized locally.
