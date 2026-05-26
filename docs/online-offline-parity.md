# Online/offline parity

## What can go wrong

The same feature can be computed differently offline vs online. For example:
- Offline: SQL `COUNT(DISTINCT workflow_id) WHERE ts >= '<ds>' - INTERVAL 90 DAY`
- Online: Redis materialization happens daily; the value reflects "as of last night 02:30 UTC"

If a model trained on offline data assumes "value at exact time t", but online serves "value at last computation t-12h", predictions are systematically wrong by a noticeable margin in cases where the user's behavior just changed.

## Our guard rails

1. **Single source of computation** — the offline SQL is the only place a feature is defined. Online is a materialization of offline, not a parallel implementation.
2. **Recency expectations encoded** — `online_ttl_hours` in `feature-registry.yaml` documents the staleness budget. If TTL expires, the key is gone; consumers see "feature missing" and can fall back rather than using a stale value.
3. **Eval pipeline** — weekly job samples 1000 random `(user_id, ds)` pairs, computes the feature both ways (online lookup vs offline SQL), and reports max divergence. Anything over 1% per feature pages the on-call.

## Known acceptable divergences

- `user_runs_last_7d` can drift up to 1 day. Acceptable — the model is trained against the same drift.
- `org_runs_last_24h` materializes every 2h; can be 2h stale. Documented in the model card for the model that uses it.

## Anti-patterns

- **Don't compute features inline in the prediction code.** Even for "easy" features. That's how online/offline divergence starts.
- **Don't add a feature without putting it in the registry.** Untracked features mean nobody can backfill if they go bad.

## Drift-monitoring job (planned)

In addition to weekly parity checks, run a daily job that compares the prediction distribution against a baseline. Sudden shifts in score distribution often catch feature-engineering bugs faster than parity checks. Tracked in OPS-2098.
