from __future__ import annotations

from ..lib.feature_store import store


class WorkflowRecommendation:
    """Score how likely this user is to like running a given workflow next."""

    FEATURES = ["user_distinct_workflows_last_90d", "user_runs_last_7d"]

    async def predict(self, user_id: str) -> tuple[float, dict[str, float]]:
        feats = await store.get_many(self.FEATURES, user_id)
        vals = {k: float(v) if v is not None else 0.0 for k, v in feats.items()}
        # Toy heuristic: higher engagement + breadth -> higher recommendation
        # affinity for new workflows.
        score = min(1.0, (vals["user_runs_last_7d"] / 50.0) * 0.5 +
                          (vals["user_distinct_workflows_last_90d"] / 20.0) * 0.5)
        return score, vals
