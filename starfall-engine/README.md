# starfall-engine

The simulation core of **Starfall**: a multi-tier supply chain model run day by day, with disruptions, cause tracing, Monte Carlo runs and recovery-strategy comparison. Plain Python with no AWS code inside, so it runs the same on a laptop, in pytest, in Lambda and in Fargate.

Part of [starfall](../starfall) · consumed by `starfall-api` (package) and `starfall-infra` (image).

## Quick start
```bash
pip install -e ".[dev]"
pytest -q
starfall validate data/chain4.json
starfall run data/scenarios/chain4_chip_outage.json --out results/
```

## Layout
| Path | What |
|---|---|
| `starfall_engine/models.py` | Network and scenario schema (the contract with starfall-api) |
| `starfall_engine/network.py` | Load, validate, topological order |
| `starfall_engine/sim.py` | Daily tick loop (phases wired, bodies TODO) |
| `worker/handler.py` | One Monte Carlo shard: Lambda/Fargate entry point |
| `data/` | Networks and scenarios |
| `bench/` | Scalability benchmark |

## Releases
Tag `vX.Y.Z` → wheel to CodeArtifact, image `starfall-engine:vX.Y.Z` to ECR, JSON Schemas attached to the GitHub release.
Set repo variables `AWS_RELEASE_ROLE_ARN` and `AWS_REGION`.
