# AIVOA.AI — AI Complaint Management System

A runnable assignment project: React + Redux Toolkit frontend, FastAPI backend, LangGraph workflow, Groq `gemma2-9b-it`, and SQL persistence.

## Run it in VS Code

Use two terminals.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

```powershell
cd frontend
npm install
npm run dev
```

Open the URL shown by Vite (usually http://localhost:5173). Click **Load sample** then **Analyze & prefill**. It works without an API key using deterministic demo mode.

## Enable Groq

Create a key at https://console.groq.com/keys and set it in `backend/.env`:

```env
GROQ_API_KEY=gsk_your_key_here
```

## PostgreSQL

The quick-start uses SQLite. For PostgreSQL, change `DATABASE_URL` in `.env` to:

```env
DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/aivoa_qms
```

## Main API routes

- `POST /api/analyze` — LangGraph intake, risk, completeness and duplicate check
- `POST /api/complaints` — save human-reviewed complaint
- `GET /api/complaints` — recent saved records
- `GET /api/health` — API mode/status

This is an educational prototype, not a validated GxP system. The UI deliberately keeps QA review and edits before records are saved.
