# starfall-api

Control plane for **Starfall**: one FastAPI app (modules `networks`, `scenarios`, `runs`, `results`) deployed as a single Lambda behind API Gateway, plus the aggregator and WebSocket notifier Lambdas.

Validates uploads with the **same pydantic models as the engine** (`starfall-engine` is a pinned dependency), so the API and the workers can never disagree about what a valid network is.

## Quick start (local)
```bash
pip install -e ../starfall-engine        # or from CodeArtifact in CI
pip install -e ".[dev]"
pytest -q
uvicorn app.main:app --reload            # http://localhost:8000/docs
```

## Contract
- Input schema: `starfall_engine.models` (versioned with the engine).
- Output: `openapi.json`, exported in CI and used by `starfall-web` to generate its typed client.
