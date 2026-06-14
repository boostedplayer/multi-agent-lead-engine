# multi-agent-lead-engine

Drop a company name in. Get back a research brief, a lead score, a personalized email, and a follow-up task — all in one API call.

Built with LangGraph + FastAPI. Four agents run in sequence, each handing off state to the next.

---

## How it works

```
company name in
      │
      ▼
Research Agent      → what does this company do, what are their pain points
      │
      ▼
Scoring Agent       → score 0–100, label it Hot / Warm / Cold
      │
   Hot or Warm?
      │
      ├─ yes → Email Agent   → write a personalized outreach email
      │
      └─ no  → skip email
      │
      ▼
CRM Update Agent    → save score + email to DB, set status, create follow-up task
```

Cold leads skip email generation. Hot leads get a follow-up task due in 3 days, Warm in 7, Cold in 30.

---

## Stack

- **LangGraph** — agent orchestration + conditional routing
- **LangChain** — LLM calls (supports OpenAI, Gemini, Groq — switch via env var)
- **FastAPI** — REST API
- **PostgreSQL** — stores leads, scores, emails, tasks
- **Redis** — caches processed results so the same lead isn't re-run
- **Streamlit** — simple UI to add leads and trigger the workflow

---

## Run it

```bash
git clone https://github.com/boostedplayer/-multi-agent-lead-engine
cd multi-agent-lead-engine
cp .env.example .env
# add your API key to .env
docker compose up --build
```

- UI → `http://localhost:8501`
- API docs → `http://localhost:8000/docs`

---

## Pick your LLM

In `.env`, set one of these:

```env
# OpenAI (default)
OPENAI_API_KEY=sk-...

# Gemini
USE_GEMINI=true
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-2.0-flash

# Groq
USE_GROQ=true
GROQ_API_KEY=...
```

---

## API

```http
POST /crm/leads                   create a lead
GET  /crm/leads                   list all leads
GET  /crm/leads/{id}              get one lead
POST /crm/process-lead/{id}       run the full agent workflow
GET  /crm/leads/{id}/score        get the AI score
GET  /crm/leads/{id}/email        get the generated email
```

---

## Tests

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Uses in-memory SQLite — no Docker needed for tests.

---

## Project layout

```
app/
├── agents/
│   ├── research_agent.py
│   ├── scoring_agent.py
│   ├── email_agent.py
│   └── crm_update_agent.py
├── graph/
│   ├── state.py        # shared state between agents
│   └── workflow.py     # LangGraph DAG
├── api/crm.py
├── models/
├── utils/              # LLM factory, Redis cache
└── main.py
frontend/app.py         # Streamlit UI
migrations/init.sql     # schema + 3 sample leads
```
