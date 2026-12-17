# Starfall

**See the cascade before it happens.**

Starfall is our implementation of the NEXUS problem statement: a multi-tier supply chain simulator on AWS that runs disruptions forward in time, traces how they cascade, and compares recovery strategies with uncertainty ranges.

This is a monorepo. The code lives in four top-level folders:

| Folder | Role |
|---|---|
| [`starfall-engine/`](starfall-engine) | Simulation core: network model, daily tick loop, disruptions, cause tracing, Monte Carlo, strategies |
| [`starfall-api/`](starfall-api) | Control plane: FastAPI on Lambda, aggregator, progress notifier |
| [`starfall-web/`](starfall-web) | React front end |
| [`starfall-infra/`](starfall-infra) | AWS CDK; `versions.json` pins which release of each folder is live |

![Architecture](docs/architecture.png)

Full design: [`docs/architecture.pdf`](docs/architecture.pdf)

## How the parts connect
```
starfall-engine ──(wheel → CodeArtifact, image → ECR, JSON Schema)──▶ starfall-api
starfall-api    ──(image → ECR, openapi.json)───────────────────────▶ starfall-web
starfall-web    ──(web/vX.Y.Z.zip → S3 artifacts)───────────────────▶ starfall-infra
starfall-infra  ──(versions.json → cdk deploy)──────────────────────▶ AWS
```
Contracts only flow one way. Each folder releases on a `vX.Y.Z` tag; deploying is a PR to `starfall-infra/versions.json`.

## Get everything
```bash
git clone https://github.com/sayantangope/starfall-workspace.git
cd starfall-workspace
```

## Run locally
```bash
cd starfall-engine && pip install -e ".[dev]" && pytest -q && cd ..
cd starfall-api && pip install -e ".[dev]" && uvicorn app.main:app --reload &   # :8000
cd starfall-web && npm install && npm run dev                                   # :5173
```

## AI tools used
List the AI tools you used here (hackathon rules require it).
