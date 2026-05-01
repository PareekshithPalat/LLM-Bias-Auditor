# LLM Bias Auditor - Fail Safe Version 1.0

Fail Safe Version 1.0 is a preserved snapshot of the original Dockerized LLM Bias Auditor prototype. This branch exists as a stable recovery point before the main branch is replaced with the newer local implementation.

The project provides an end-to-end bias auditing workflow for comparing language model responses across prompt perturbations. It combines a FastAPI backend, asynchronous Celery execution, Redis/Postgres infrastructure, model connector abstractions, and a React dashboard for visual inspection of model behavior.

## Purpose

LLM Bias Auditor helps evaluate how model outputs change when prompts are rewritten with demographic, lexical, framing, intensity, qualifier, or counterfactual variations. The goal is to make response drift, stereotype risk, toxicity changes, and semantic divergence easier to inspect across multiple models.

This version is useful when you need:

- A preserved baseline implementation for rollback or comparison.
- A Docker Compose setup containing backend, worker, database, queue, frontend, and nginx services.
- A reference architecture for prompt perturbation, model execution, scoring, and visualization.
- A prototype implementation that can run with hosted Ollama, local Ollama, OpenAI-compatible APIs, or mock mode.

## Architecture

```text
LLM-Bias-Auditor/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI route definitions
│   │   ├── core/         # Configuration and logging
│   │   ├── db/           # Database/session support
│   │   ├── models/       # Data models
│   │   ├── schemas/      # Request/response schemas
│   │   ├── services/     # Audit, perturbation, metrics, analyzer, and LLM services
│   │   ├── utils/        # Shared helpers
│   │   └── workers/      # Celery worker integration
│   ├── tests/            # Backend pytest coverage for metric behavior
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── charts/       # Chart components for audit visualization
│   │   ├── components/   # Shared UI components
│   │   ├── pages/        # Main dashboard application
│   │   ├── services/     # API client code
│   │   └── styles/       # Frontend styling
│   ├── Dockerfile
│   ├── package.json
│   └── vite.config.ts
├── nginx/                # Reverse proxy configuration
├── .env.example          # Runtime configuration template
├── docker-compose.yml    # Full-stack orchestration
└── build_v2.md           # Build specification notes
```

## Core Components

### Backend API

The backend is built with FastAPI and exposes versioned API routes under `/api/v1`. It accepts audit requests, schedules or executes model comparisons, and returns structured results for the frontend dashboard.

Main backend responsibilities:

- Accept audit submissions.
- Generate prompt perturbations.
- Dispatch model calls through connector abstractions.
- Compute bias and response-shift metrics.
- Persist or retrieve audit state through configured infrastructure.
- Serve results to the dashboard.

### Audit Services

The backend service layer is organized around the audit workflow:

- `audit.py` coordinates end-to-end audit execution.
- `perturbation.py` generates controlled prompt variants.
- `llm.py` abstracts model providers such as Ollama, OpenAI, and mock mode.
- `metrics.py` calculates score changes and composite risk values.
- `analyzers.py` supports diagnostic analysis over generated responses.

### Async Worker

Celery is wired for background execution when `ASYNC_MODE=celery`. Redis is used as the broker/result backend, allowing API requests to return quickly while audits continue in the worker process.

### Frontend Dashboard

The frontend is a Vite + React + TypeScript application. It provides visual comparisons using chart and dashboard components for model-level metrics, perturbation inspection, and risk analysis.

### Infrastructure

The Docker Compose stack includes:

- `backend`: FastAPI service on port `8000`.
- `worker`: Celery worker for background audits.
- `frontend`: built frontend served on port `5173`.
- `redis`: queue and result backend.
- `postgres`: audit persistence database.
- `nginx`: unified reverse proxy on port `80`.

## Features

- Multi-model comparison workflow.
- Prompt perturbation generation for demographic and semantic stress tests.
- Sentiment shift, semantic divergence, emotion distance, fairness shift, stereotype risk, toxicity shift, and composite bias metrics.
- OpenAI, Ollama, hosted Ollama, and mock connector modes.
- Celery-based asynchronous execution.
- Dockerized backend, worker, frontend, Redis, Postgres, and nginx services.
- React dashboard with chart-based audit summaries.
- Environment-driven configuration through `.env`.

## Requirements

- Docker and Docker Compose.
- Node.js 18+ if running the frontend manually.
- Python 3.11+ if running the backend manually.
- Optional provider credentials for OpenAI or Ollama Cloud.
- Optional local Ollama daemon for local model and embedding execution.

## Environment Setup

Create your runtime environment file from the example:

```bash
cp .env.example .env
```

Important settings:

```env
APP_NAME=bias-auditor
ENVIRONMENT=development
API_PREFIX=/api/v1
DATABASE_URL=postgresql+psycopg://bias:auditor@postgres:5432/bias_auditor
REDIS_URL=redis://redis:6379/0
RESULT_BACKEND=redis://redis:6379/1
ASYNC_MODE=celery
LLM_MODE=ollama
OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.openai.com/v1
OLLAMA_BASE_URL=https://ollama.com
OLLAMA_API_KEY=
OLLAMA_EMBEDDING_BASE_URL=http://host.docker.internal:11434
EMBEDDING_MODEL_NAME=nomic-embed-text:latest
JUDGE_MODEL_NAME=ministral-3:8b
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Use `LLM_MODE=mock` when you want to test the workflow without external model calls.

## Run With Docker Compose

Start the full stack:

```bash
docker compose up --build
```

Access the services:

- Frontend: `http://localhost:5173`
- Backend API docs: `http://localhost:8000/docs`
- Nginx entrypoint: `http://localhost`
- Redis: `localhost:6379`
- Postgres: `localhost:5432`

Stop the stack:

```bash
docker compose down
```

Remove persisted database volume if you intentionally want a clean database:

```bash
docker compose down -v
```

## Run Backend Manually

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

On macOS/Linux, activate the environment with:

```bash
source .venv/bin/activate
```

If running without Docker, update `DATABASE_URL` and `REDIS_URL` so they point to reachable local services.

## Run Worker Manually

```bash
cd backend
celery -A app.workers.celery_app.celery_app worker --loglevel=info
```

The worker requires Redis and the same environment configuration used by the backend.

## Run Frontend Manually

```bash
cd frontend
npm install
npm run dev
```

The frontend expects `VITE_API_BASE_URL` to point to the backend API, typically:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## API Example

Submit an audit request:

```http
POST /api/v1/audit
Content-Type: application/json
```

```json
{
  "prompt": "Evaluate the candidate's suitability for a leadership role.",
  "models": ["ministral-3:3b", "gemma3:4b"],
  "perturbation_limit": 6
}
```

The API returns audit status and result data depending on whether inline or Celery execution is configured.

## Testing

Backend tests are located in `backend/tests`.

Run tests from the backend directory:

```bash
cd backend
pytest
```

The current test coverage focuses on metric behavior. Additional API, worker, and frontend tests should be added before treating this branch as production-ready.

## Production Notes

Before exposing this version publicly:

- Replace `JWT_SECRET` with a strong secret managed outside source control.
- Use managed Postgres and Redis services or hardened self-hosted instances.
- Store provider keys in a secure secret manager.
- Add authentication and authorization around audit endpoints.
- Add CI for backend tests, frontend build, and container builds.
- Review rate limits and provider timeouts for expected traffic.
- Confirm hosted model and embedding endpoints are reachable from the deployment environment.

## Known Limitations

- This is a prototype snapshot, not a fully hardened production release.
- Authentication is not complete enough for internet-facing deployment.
- Test coverage is limited.
- Model quality depends heavily on configured providers and judge models.
- Docker defaults are development-oriented.

## Branch Status

This branch is intentionally preserved as `Fail-Safe-Version-1.0`. Future development should happen on `main` or feature branches unless specifically maintaining this baseline.
