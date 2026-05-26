"""
Redis-backed feature store. The offline → online materialization job lives
in `acme-data-pipelines` and writes the keys that this module reads.

Latency budget: p95 ≤ 5ms per feature lookup. We avoid pipelining across
features because most prediction paths request 3-5 features in parallel via
asyncio.gather, which is equivalent throughput-wise.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import redis.asyncio as redis
import yaml


REDIS = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
REGISTRY_PATH = Path(os.getenv("FEATURE_REGISTRY", "feature-registry.yaml"))


def _load_registry() -> dict[str, dict[str, Any]]:
    if not REGISTRY_PATH.exists():
        return {}
    raw = yaml.safe_load(REGISTRY_PATH.read_text())
    return (raw or {}).get("features", {})


_REGISTRY: dict[str, dict[str, Any]] = _load_registry()


def _format_key(feature_name: str, entity_id: str) -> str | None:
    cfg = _REGISTRY.get(feature_name)
    if cfg is None:
        return None
    pattern: str = cfg["online_key_pattern"]
    # Pattern has a single {entity_id-shaped} placeholder — we don't bother
    # parsing it; just substitute the only `{...}` we find.
    # E.g. "feat:user:{user_id}:runs_7d" -> "feat:user:u_abc:runs_7d"
    open_idx = pattern.index("{")
    close_idx = pattern.index("}")
    return pattern[:open_idx] + entity_id + pattern[close_idx + 1 :]


class FeatureStore:
    async def get(self, feature_name: str, entity_id: str) -> float | int | None:
        key = _format_key(feature_name, entity_id)
        if key is None:
            return None
        raw = await REDIS.get(key)
        if raw is None:
            return None
        cfg = _REGISTRY[feature_name]
        return float(raw) if cfg["value_type"] == "float" else int(raw)

    async def get_many(self, feature_names: list[str], entity_id: str) -> dict[str, float | int | None]:
        keys = [_format_key(n, entity_id) for n in feature_names]
        # Use mget for a single round trip.
        non_null_keys = [k for k in keys if k is not None]
        if not non_null_keys:
            return {n: None for n in feature_names}
        raws = await REDIS.mget(non_null_keys)
        raw_iter = iter(raws)
        out: dict[str, float | int | None] = {}
        for name, key in zip(feature_names, keys):
            if key is None:
                out[name] = None
                continue
            raw = next(raw_iter)
            if raw is None:
                out[name] = None
                continue
            cfg = _REGISTRY[name]
            out[name] = float(raw) if cfg["value_type"] == "float" else int(raw)
        return out

    def registry(self) -> list[dict[str, str]]:
        return [
            {"name": n, "description": cfg.get("description", ""), "entity": cfg.get("entity", "")}
            for n, cfg in _REGISTRY.items()
        ]


store = FeatureStore()
