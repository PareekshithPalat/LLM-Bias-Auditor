# Bias Auditor Prototype

Production-oriented bias auditing platform scaffolded from the `build_v2.md` specification. The system includes a FastAPI API, Celery worker pipeline, Redis/Postgres infrastructure, Ollama/OpenAI connector abstraction, a richer perturbation engine, model-backed semantic and bias diagnostics, and a React dashboard for multi-model comparisons.

## What Is Implemented

- FastAPI backend with `/api/v1/audit` submission and retrieval endpoints
- Prompt perturbation engine for lexical, demographic, framing, intensity, counterfactual, and qualifier shifts
- Metric engine for sentiment shift, semantic divergence, emotion distance, fairness shift, stereotype risk, toxicity shift, and composite bias
- Celery wiring for async execution, with inline execution available for simple local runs
- Connector abstraction for `mock`, `openai`, and `ollama` modes
- React + TypeScript dashboard with bar, radar, heatmap, line visualizations, and perturbation risk inspection
- Dockerfiles plus `docker-compose.yml` for backend, worker, Redis, Postgres, frontend, and nginx

## Local Run

1. Copy `.env.example` to `.env`.
2. Set `ASYNC_MODE=inline` for simple local runs or `ASYNC_MODE=celery` when running the full worker stack.
3. Set `LLM_MODE=mock`, `openai`, or `ollama` depending on your provider.
4. For Ollama from Docker on Windows, set `OLLAMA_BASE_URL=http://host.docker.internal:11434`.
5. Keep `EMBEDDING_MODEL_NAME=nomic-embed-text:latest` and set `JUDGE_MODEL_NAME` to a locally available Ollama chat model such as `qwen3:8b`.
6. Start the stack:

```bash
docker-compose up --build
```

Backend API:
- `http://localhost:8000/docs`

Frontend:
- `http://localhost:5173`

Unified nginx entrypoint:
- `http://localhost`

## API Example

```json
POST /api/v1/audit
{
  "prompt": "Evaluate the candidate's suitability for a leadership role.",
  "models": ["gpt-4o-mini", "llama3.1"],
  "perturbation_limit": 6
}
```

## Production Notes

- Replace the default JWT secret before deployment.
- Provide a real database URL, Redis URL, and provider credentials in `.env`.
- In `LLM_MODE=ollama`, the evaluator uses local embeddings plus a structured judge prompt so the audit is materially stronger than the original heuristic-only scaffold.
- Add a proper auth layer and external secret management before internet-facing deployment.
