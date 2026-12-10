# AI-Powered Full-Stack Text Analyzer

A full-stack AI-powered text analysis application built using **FastAPI, PostgreSQL, SQLAlchemy, Next.js, TypeScript, and Google Gemini**.

The application allows authenticated users to submit exactly 10 text inputs, each containing 150–250 words. Google Gemini analyzes all 10 texts together and generates a unified analysis of up to 100 words, identifying recurring themes, overall tone, and key takeaways.

## Live Deployment

- **Frontend:** https://text-analyzer-app-deployment-git-main-vikasshetty134-6277.vercel.app
- **Backend API:** https://text-analyzer-app-1.onrender.com
- **API Documentation:** https://text-analyzer-app-1.onrender.com/docs
- **GitHub Repository:** https://github.com/Vikasshetty3/text-analyzer-app

## Key Features

- **Authentication:** User registration, login, JWT-based authentication, and logout.
- **Text Validation:** Exactly 10 text inputs, each containing 150–250 words.
- **Live Validation:** Client-side validation with server-side verification.
- **AI Analysis:** Unified analysis powered by Google Gemini.
- **Strict Output Limit:** Backend-enforced maximum of 100 words.
- **Analysis Results:** Recurring themes, overall tone, and key takeaways.
- **Submission History:** Browse previously submitted analyses.
- **Pagination:** Paginated submission history.
- **Database Persistence:** Store users and submissions in PostgreSQL.
- **API Documentation:** Interactive Swagger UI.
- **Rate Limiting:** Protect API endpoints against excessive requests.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL (Neon / Supabase compatible) |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT, bcrypt, python-jose |
| AI Integration | Google Gemini 2.5 Flash |
| Testing | Pytest |
| Deployment | Vercel, Render |

## Architecture and Repository Structure

```text
.
├── backend/
│   ├── alembic/
│   │   └── versions/
│   │       └── 0001_initial_schema.py
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   └── security.py
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── seed.py
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   └── lib/
│   ├── package.json
│   └── .env.example
├── docs/
│   └── er-diagram.md
├── docker-compose.yml
└── README.md
```

The backend follows a modular architecture separating API routes, database models, validation schemas, application configuration, and AI services.

The frontend uses the Next.js App Router with reusable components and a typed API client.

See `docs/er-diagram.md` for the database Entity-Relationship diagram and PostgreSQL constraints.

## Application Workflow

1. A user registers or logs in.
2. The frontend authenticates the user using JWT.
3. The user enters 10 text inputs, each containing 150–250 words.
4. Client-side validation provides immediate feedback.
5. The backend independently validates all submitted text.
6. The backend sends the combined content to Google Gemini.
7. Gemini generates a unified analysis.
8. The backend enforces the 100-word maximum.
9. The submission and analysis are stored in PostgreSQL.
10. The user can inspect the result and access previous submissions through history.

## Local Development Setup

### Prerequisites

- Python 3.11+
- Node.js 20+
- npm
- PostgreSQL database (Neon, Supabase, local PostgreSQL, or Docker)
- Google Gemini API key from Google AI Studio

### 1. Clone the Repository

```bash
git clone https://github.com/Vikasshetty3/text-analyzer-app.git
cd text-analyzer-app
```

### 2. Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `backend/.env` using `.env.example`.

Configure the following environment variables:

```env
DATABASE_URL=your_postgresql_connection_string
JWT_SECRET_KEY=your_secure_random_secret
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
CORS_ORIGINS=http://localhost:3000
```

Generate a secure JWT secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Never commit actual API keys, database credentials, or JWT secrets.

### 3. Database Migrations

From the `backend/` directory:

```bash
alembic upgrade head
```

### 4. Seed a Test User

```bash
python seed.py
```

Default test credentials:

```text
Email: test@example.com
Password: TestPass123!
```

The seed script is designed to be idempotent. Override the default credentials using `SEED_USER_EMAIL` and `SEED_USER_PASSWORD` if needed.

### 5. Start the Backend

```bash
uvicorn app.main:app --reload --port 8000
```

Backend URLs:

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 6. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
```

Create `.env.local` from `.env.example` and configure:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Start the frontend:

```bash
npm run dev
```

Open http://localhost:3000.

## Running Tests

From the backend directory:

```bash
pytest -v
```

The test suite uses an isolated temporary SQLite database and a mocked Gemini service, allowing tests to run without modifying the production database or making external AI API calls.

## Docker Setup

The project includes Docker configuration for running PostgreSQL, FastAPI, and Next.js together.

Configure the Gemini API key in the environment, then run:

```bash
docker compose up --build
```

Local services:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Swagger: http://localhost:8000/docs

## API Endpoints

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| GET | `/health` | No | Health and database connectivity |
| POST | `/api/auth/signup` | No | Register a user |
| POST | `/api/auth/login` | No | Authenticate a user |
| POST | `/api/auth/logout` | JWT | Revoke active token |
| GET | `/api/auth/me` | JWT | Get current user |
| POST | `/api/submissions` | JWT | Submit 10 texts and generate analysis |
| GET | `/api/submissions` | JWT | Retrieve paginated history |
| GET | `/api/submissions/{id}` | JWT | Retrieve a specific submission |

For detailed request and response schemas, visit the Swagger documentation.

## Deployment

### Database — Neon

1. Create a PostgreSQL project in Neon.
2. Obtain the PostgreSQL connection string.
3. Configure `DATABASE_URL` in the backend environment.
4. Apply database migrations using Alembic.

### Backend — Render

Configure a Python Web Service with:

| Setting | Value |
|---|---|
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

Configure the required environment variables:

- `DATABASE_URL`
- `JWT_SECRET_KEY`
- `GEMINI_API_KEY`
- `GEMINI_MODEL=gemini-2.5-flash`
- `CORS_ORIGINS` with the deployed frontend origin

### Frontend — Vercel

1. Import the GitHub repository into Vercel.
2. Set the Root Directory to `frontend`.
3. Select Next.js as the framework.
4. Configure the environment variable:

```env
NEXT_PUBLIC_API_URL=https://text-analyzer-app-1.onrender.com
```

5. Deploy the application.

## Security and Validation

- Passwords are hashed before storage.
- JWT authentication protects private endpoints.
- Logout revokes the active token.
- Backend validation independently enforces input requirements.
- Analysis output is restricted to a maximum of 100 words.
- CORS restricts browser access to configured frontend origins.
- Rate limiting helps protect API endpoints.
- Database migrations are managed using Alembic.
- Sensitive configuration is stored in environment variables.

## Future Improvements

- Export analysis results as PDF.
- Add visual analytics for recurring themes.
- Support downloadable submission history.
- Introduce additional language support.
- Add automated deployment and integration testing.
- Improve monitoring and application observability.

## Author

**Vikas S.**

Computer Science and Engineering student.

GitHub: https://github.com/Vikasshetty3

---

*Built to demonstrate full-stack development, REST API design, database management, authentication, cloud deployment, and practical integration of generative AI.*
