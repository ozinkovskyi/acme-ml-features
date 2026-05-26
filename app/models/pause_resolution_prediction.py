from __future__ import annotations

from ..lib.feature_store import store


class PauseResolutionPrediction:
    """
    Predict whether a paused run will eventually be approved. Uses both
    user-level and workflow-level features (interaction term).
    """

    FEATURES = ["user_pause_rate_last_30d", "workflow_failure_rate_last_7d"]

    async def predict(self, entity_id: str) -> tuple[float, dict[str, float]]:
        # entity_id format: "user_id:workflow_id" — split.
        try:
            user_id, workflow_id = entity_id.split(":", 1)
        except ValueError:
            return 0.5, {}
        user_feats = await store.get_many([self.FEATURES[0]], user_id)
        wf_feats = await store.get_many([self.FEATURES[1]], workflow_id)
        vals = {
            self.FEATURES[0]: float(user_feats[self.FEATURES[0]]) if user_feats[self.FEATURES[0]] is not None else 0.0,
            self.FEATURES[1]: float(wf_feats[self.FEATURES[1]]) if wf_feats[self.FEATURES[1]] is not None else 0.0,
        }
        # High user pause rate + low workflow failure rate => likely approved.
        score = max(0.0, min(1.0, 0.5 + 0.4 * vals[self.FEATURES[0]] - 0.3 * vals[self.FEATURES[1]]))
        return score, vals
