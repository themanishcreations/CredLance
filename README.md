# Credlance

Credlance is an AI-powered freelancer verification, pricing intelligence, and hiring risk analysis SaaS for HR teams, startups, agencies, and founders.

## What Is Included

- Next.js 15 frontend with TypeScript, TailwindCSS, shadcn-style components, Framer Motion, Recharts, Zustand, Clerk provider, dark mode, and multi-currency selector.
- FastAPI backend with modular AI agents, async external API clients, rate limiting, CORS, SQLAlchemy models, and development-time schema creation.
- PostgreSQL schema in `database/schema.sql`.
- AI pipeline documentation in `ai/agents.md`.
- Environment-driven integrations for Clerk, Supabase Storage, OpenAI, DeepSeek, GitHub, HuggingFace, OCR.Space, Microlink, ScreenshotOne, and ExchangeRate.host.

## Local Setup

1. Copy `.env.example` to `.env` and fill required keys.
2. Install frontend dependencies:

```bash
npm install
```

3. Create and activate a Python environment, then install backend dependencies:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

4. Start the backend:

```bash
uvicorn app.main:app --reload --port 8000
```

5. Start the frontend from the repo root:

```bash
npm run dev
```

Open `http://localhost:3000`.

## Production Deployment

### Frontend: Vercel

- Set project root to `frontend`.
- Add `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` and `NEXT_PUBLIC_API_URL`.
- Build command: `npm run build`.

### Backend: Railway or Render

- Set root to `backend`.
- Install command: `pip install -r requirements.txt`.
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- Add `DATABASE_URL` with PostgreSQL, plus provider keys as needed.
- Set `ALLOWED_ORIGINS` to your Vercel domain.

### Database

Run `database/schema.sql` against PostgreSQL, or let SQLAlchemy create tables in development. For production, add Alembic migrations before data-bearing releases.

## MVP Flow

1. Upload PDF/DOCX resume in Candidate Analysis.
2. Analyze GitHub username in GitHub Intelligence.
3. Calculate rate fairness in Pricing Insights.
4. Review reports, notes, comparison rows, PDF/share/email actions, and final recommendation structure.

## Future Model Training

The pricing interface is already separated from the UI and API contract, so the heuristic engine can be replaced by XGBoost later using Upwork/Freelancer market data without changing frontend calls.
