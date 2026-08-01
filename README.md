# AIVOA.AI — AI-Powered Customer Complaint Management System

A full-stack prototype for logging and triaging pharmaceutical API/FDF customer complaints. The application accepts customer complaint text, uses an AI-oriented LangGraph workflow to prefill a controlled complaint form and generate a preliminary risk assessment, then saves the human-reviewed record in SQL storage.

> Educational assessment prototype only — not a validated GxP system. AI outputs are recommendations and require QA review before a complaint is saved.

## Features

- **AI complaint intake:** Paste a complaint email or text and prefill customer, product, batch, quantity, date, complaint type, priority, and severity fields.
- **AI risk assessment:** Preliminary Low / Medium / High / Critical classification with a 1–10 score and immediate QA actions.
- **Human-in-the-loop review:** All generated fields remain editable before the user saves the complaint.
- **Complaint persistence:** Saves a traceable complaint ID and record in a SQL database.
- **Offline demo mode:** The complete workflow runs without an API key, enabling a reliable demo for reviewers.
- **Groq-ready AI mode:** Add a Groq API key to use `gemma2-9b-it` for live extraction.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | React, Vite, Redux Toolkit, Google Inter font |
| Backend | Python, FastAPI, SQLAlchemy |
| AI workflow | LangGraph |
| LLM | Groq `gemma2-9b-it` (optional) |
| Database | SQLite for quick demo; PostgreSQL-ready configuration |

## Architecture

```text
Complaint text/email
        ↓
React + Redux form
        ↓ POST /api/analyze
FastAPI → LangGraph workflow
  1. Extract structured complaint data
  2. Assess preliminary risk
  3. Check required details
        ↓
Reviewer edits / approves form
        ↓ POST /api/complaints
SQL complaint record + traceable ID
```

## Quick Start

### Prerequisites

- Python **3.12** recommended
- Node.js 18+
- npm

### 1. Start the backend

Open a terminal at the project root:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

The API starts at `http://127.0.0.1:8000`.

### 2. Start the frontend

Open a second terminal at the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal, usually `http://localhost:5173`.

## Enable Groq AI (Optional)

The app works in deterministic offline demo mode by default. To use Groq:

1. Create an API key at [Groq Console](https://console.groq.com/keys).
2. Open `backend/.env`.
3. Add your key:

```env
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=gemma2-9b-it
```

Restart the backend. Never commit `.env` or API keys to GitHub.

## PostgreSQL Configuration (Optional)

The default database is local SQLite for easy evaluation. To use PostgreSQL, update `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/aivoa_qms
```

Database tables are created automatically when the API starts.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Backend health and current AI mode |
| `POST` | `/api/analyze` | Analyze complaint text and return prefilled data + risk assessment |
| `POST` | `/api/complaints` | Save a reviewer-approved complaint |
| `GET` | `/api/complaints` | Fetch recent complaint records |

## Demo Workflow

1. Start the backend and frontend.
2. Paste a pharmaceutical complaint, or select **Load sample**.
3. Select **Analyze & prefill**.
4. Explain the extracted fields, risk score, and immediate QA actions.
5. Review and correct AI suggestions — this demonstrates controlled human QA oversight.
6. Select **Save complaint** and show the generated complaint ID.
7. Briefly walk through `frontend/src`, `backend/app/main.py`, and `backend/app/graph.py`.

## Example Complaint

```text
From: Sunrise Pharma Distributors

Product: Metformin Tablets 500 mg
Batch: MET-25-014

During incoming inspection, 18 cartons were found with broken blister pockets and tablets exposed to moisture. Approximately 360 tablets may be affected. No patient adverse event has been reported. Please investigate this packaging defect urgently.
```

## Product Decisions

- **QA remains accountable:** The system does not automatically make final quality or patient-safety decisions.
- **Explainable triage:** Risk classification is displayed alongside the rationale and recommended immediate actions.
- **Practical evaluation experience:** Offline mode allows reviewers to demonstrate the workflow without needing a live LLM credential.

## Future Enhancements

- PDF/DOCX/email parsing and OCR
- Similarity-based duplicate complaint detection
- CAPA recommendations and complaint trend analytics
- Audit trails, electronic signatures, role-based access, and validated GxP controls

## Author

Submitted as part of the AIVOA.AI Round 1 AI Product Engineer assessment.