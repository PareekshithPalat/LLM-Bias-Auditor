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

## Cloud-Backed Run

1. Copy `.env.example` to `.env`.
2. Use `ASYNC_MODE=celery` for cloud-backed audits so the request returns quickly and the worker finishes analysis in the background.
3. For Ollama Cloud, keep `LLM_MODE=ollama`, set `OLLAMA_BASE_URL=https://ollama.com`, and provide `OLLAMA_API_KEY`.
4. Use cloud-hosted comparison models such as `gemma3:4b` and `ministral-3:3b`.
5. Use a stronger cloud-hosted judge model such as `ministral-3:8b`.
6. Semantic scoring uses the lightweight local embedding model `nomic-embed-text` through `OLLAMA_EMBEDDING_BASE_URL=http://host.docker.internal:11434`.
7. Start the stack:

```bash
docker compose up --build
```

The frontend defaults to the cloud-friendly comparison pair:

```text
gemma3:4b,ministral-3:3b
```

The backend records per-model latency and throughput so you can compare not only bias scores but also runtime performance.

## Local Ollama Run

If you want to switch back to a local Ollama daemon later:

1. Set `LLM_MODE=ollama`.
2. Set `OLLAMA_BASE_URL=http://host.docker.internal:11434` when Docker needs to reach the host machine.
3. Leave `OLLAMA_API_KEY=` empty.
4. Choose only locally installed Ollama models that fit the machine.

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
  "models": ["ministral-3:3b", "gemma3:4b"],
  "perturbation_limit": 6
}
```

## Production Notes

- Replace the default JWT secret before deployment.
- Provide a real database URL, Redis URL, and provider credentials in `.env`.
- In `LLM_MODE=ollama` with `OLLAMA_API_KEY`, generation and judging use hosted Ollama Cloud models. Semantic scoring uses a real embedding model via the local Ollama daemon, which removes the old hash-based approximation.
- Add a proper auth layer and external secret management before internet-facing deployment.
