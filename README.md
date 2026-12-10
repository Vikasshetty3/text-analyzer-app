# Text Analyzer App

Full-stack AI Text Analyzer application built with **FastAPI**, **PostgreSQL (Neon/Supabase)**, **SQLAlchemy + Alembic**, **JWT Auth (bcrypt + python-jose)**, **Google Gemini (`gemini-1.5-flash`)**, and **Next.js (App Router, TypeScript, Tailwind CSS)**.

Users authenticate, submit **exactly 10 text boxes (150–250 words each)** with live client-side and server-side validation, receive **one unified <=100-word Gemini analysis** (themes, tone, key takeaways) strictly enforced in backend code, and browse their paginated submission history.

---

## Architecture & Repository Structure

```text
.
├── backend/
│   ├── alembic/
│   │   ├── versions/0001_initial_schema.py
│   │   ├── env.py
│   │   └── script.py.mako
│   ├── app/
│   │   ├── core/          # Config, database session, JWT + bcrypt security, rate limiting
│   │   ├── models/        # SQLAlchemy ORM models (users, submissions, revoked_tokens)
│   │   ├── routers/       # FastAPI routes (/api/auth/*, /api/submissions/*)
│   │   ├── schemas/       # Pydantic request/response & OpenAPI error schemas
│   │   ├── services/      # Google Gemini client + word count / 100-word cap enforcement
│   │   └── main.py        # FastAPI app, Swagger config, CORS, exception handlers
│   ├── tests/             # Pytest suite for auth, submissions, caching, and rate limiting
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── seed.py            # Idempotent test user seed script
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/           # Next.js App Router pages (/, /login, /signup, /analyze, /history)
│   │   ├── components/    # Navbar, AuthForm, SubmissionForm, AnalysisResult, HistoryList, StateViews
│   │   └── lib/           # Typed API client, AuthContext, word-count validator
│   ├── Dockerfile
│   ├── package.json
│   └── .env.example
├── docs/
│   └── er-diagram.md      # Mermaid ER diagram and PostgreSQL constraints
├── docker-compose.yml
└── README.md
```

See [docs/er-diagram.md](docs/er-diagram.md) for the database Entity-Relationship diagram and constraint definitions.

---

## Local Development Setup

### Prerequisites
- Python 3.11+
- Node.js 20+ and npm
- PostgreSQL database (free tier on [Neon](https://neon.tech) or [Supabase](https://supabase.com), or local PostgreSQL / Docker)
- Google Gemini API key ([Google AI Studio](https://aistudio.google.com/apikey))

### 1. Backend Setup (`backend/`)

```bash
cd backend
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Create `backend/.env` from `backend/.env.example`:

```bash
cp .env.example .env
```

Edit `backend/.env` with your real values:
- `DATABASE_URL`: Your Neon/Supabase PostgreSQL connection string (e.g. `postgresql://user:password@ep-example.aws.neon.tech/neondb?sslmode=require`)
- `JWT_SECRET_KEY`: A strong random secret (`python -c "import secrets; print(secrets.token_urlsafe(32))"`)
- `GEMINI_API_KEY`: Your Google Gemini API key
- `CORS_ORIGINS`: `http://localhost:3000`

### 2. Run Database Migrations

From `backend/` (with virtual environment activated):

```bash
alembic upgrade head
```

### 3. Seed a Test User

```bash
python seed.py
```

By default, this creates an idempotent test account:
- **Email**: `test@example.com`
- **Password**: `TestPass123!`

Override via `SEED_USER_EMAIL` and `SEED_USER_PASSWORD` environment variables if desired.

### 4. Start the Backend API

```bash
uvicorn app.main:app --reload --port 8000
```

- API Base URL: `http://localhost:8000`
- Interactive Swagger Docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 5. Frontend Setup (`frontend/`)

In a new terminal:

```bash
cd frontend
npm install
cp .env.example .env.local
```

Ensure `frontend/.env.local` points to your running backend:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Start the Next.js dev server:

```bash
npm run dev
```

Open `http://localhost:3000` in your browser.

---

## Running Tests (Pytest)

From `backend/`:

```bash
pytest -v
```

The test suite uses an isolated temporary SQLite database and a mocked Gemini service so tests run fast without external API calls or modifying your Neon database.

---

## Docker Setup (Bonus)

To run PostgreSQL, the FastAPI backend, and the Next.js frontend together locally:

```bash
# Provide your Gemini API key in the environment or a root .env file
export GEMINI_API_KEY=your-gemini-api-key
docker compose up --build
```

- Frontend: `http://localhost:3000`
- Backend Swagger: `http://localhost:8000/docs`

---

## API Endpoints Overview

| Method | Endpoint | Auth | Description | Status Codes |
|---|---|---|---|---|
| `GET` | `/health` | No | Health & DB connectivity check | `200` |
| `POST` | `/api/auth/signup` | No | Register user & issue JWT | `201`, `400`, `422` |
| `POST` | `/api/auth/login` | No | Authenticate & issue JWT | `200`, `401`, `422` |
| `POST` | `/api/auth/logout` | Bearer JWT | Revoke active JWT | `200`, `401` |
| `GET` | `/api/auth/me` | Bearer JWT | Current user profile | `200`, `401` |
| `POST` | `/api/submissions` | Bearer JWT | Validate 10 texts, analyze via Gemini (`<=100` words), store | `201`, `400`, `401`, `422`, `429`, `502`, `503` |
| `GET` | `/api/submissions` | Bearer JWT | Paginated history (`page`, `page_size`) | `200`, `401`, `422` |
| `GET` | `/api/submissions/{id}` | Bearer JWT | Single submission detail (owner-only) | `200`, `401`, `403`, `404`, `422` |

---

## Deployment Guide

### Database (Neon)
1. Create a Neon project and copy the pooled/direct PostgreSQL connection string (`?sslmode=require`).
2. Run `DATABASE_URL="<neon-url>" alembic upgrade head` once from `backend/` (or configure a Render release command).

### Backend (Render)
1. Create a new **Web Service** pointing to `backend/` (or using `backend/Dockerfile`).
2. **Build Command**: `pip install -r requirements.txt`
3. **Start Command**: `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Set environment variables: `DATABASE_URL`, `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-1.5-flash`, `CORS_ORIGINS=https://<your-vercel-domain>`.

### Frontend (Vercel)
1. Import the repo in Vercel and set **Root Directory** to `frontend`.
2. Set environment variable `NEXT_PUBLIC_API_URL=https://<your-render-backend>.onrender.com`.
3. Deploy.
