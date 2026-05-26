# acme-ml-features

Online feature store + model serving for Acme. Reads features computed by `acme-data-pipelines` (offline, daily) from Snowflake, materializes them into Redis for online serving (≤ 50ms p95), and serves predictions via a gRPC + REST API.

## Models in production

| Model | Use case | Owner |
|---|---|---|
| `churn_risk_30d` | Predict whether a user will stop using Acme in next 30d | growth-ml |
| `workflow_recommendation` | Recommend next workflow to try | growth-ml |
| `pause_resolution_prediction` | Predict whether a paused run will eventually succeed | platform-ml |

## Quickstart

```bash
poetry install
poetry run uvicorn app.main:app --reload --port 3019
```

```bash
curl -X POST http://localhost:3019/predict/churn_risk_30d \
  -H 'content-type: application/json' \
  -d '{"user_id": "u_abc123"}'
```

## Docs

- [Feature schema](./docs/feature-schema.md)
- [Model cards](./docs/models/) — one card per model
- [Online/offline parity](./docs/online-offline-parity.md)
