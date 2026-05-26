# Feature schema

## Source of truth

`feature-registry.yaml` at the repo root. Every feature MUST be listed there before either the offline pipeline or the online serving code references it.

## Lifecycle

1. **Define** — add an entry to `feature-registry.yaml`. Open a PR. Other ML engineers review.
2. **Offline implementation** — add the SQL in `acme-data-pipelines/dags/sql/`. The DAG `user_engagement_features.py` (or `org_*`) picks it up.
3. **Backfill** — run `ml_feature_backfill` DAG with the new feature's name + a date range
4. **Online materialization** — a separate worker (in `acme-data-pipelines`) reads from Snowflake daily and writes Redis keys per the `online_key_pattern`
5. **Use** — reference by name in a model's `FEATURES = [...]` list

## Why we need both offline and online

- **Training** uses offline (Snowflake). All historical values; cheap reads from columnar storage.
- **Inference** uses online (Redis). Sub-ms reads; only the latest value per entity.

If they drift, predictions are biased. See [online-offline-parity.md](./online-offline-parity.md).
