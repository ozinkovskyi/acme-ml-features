from __future__ import annotations

from ..lib.feature_store import store


class ChurnRisk30d:
    """
    Logistic regression model that predicts P(user churns in next 30 days).

    Features (must be present in Redis for prediction to succeed):
      - user_runs_last_7d
      - user_pause_rate_last_30d
      - user_distinct_workflows_last_90d
    """

    FEATURES = [
        "user_runs_last_7d",
        "user_pause_rate_last_30d",
        "user_distinct_workflows_last_90d",
    ]

    # Coefficients loaded from a pickled sklearn pipeline at process start.
    # Hard-coded here for the public scaffold; production reads from S3.
    _COEFS = {
        "user_runs_last_7d": -0.04,
        "user_pause_rate_last_30d": 0.62,
        "user_distinct_workflows_last_90d": -0.018,
    }
    _INTERCEPT = -1.85

    async def predict(self, user_id: str) -> tuple[float, dict[str, float]]:
        feats = await store.get_many(self.FEATURES, user_id)
        # Default missing features to 0. In production we'd surface this as
        # a degraded-prediction warning, not silently default.
        vals = {k: float(v) if v is not None else 0.0 for k, v in feats.items()}
        z = self._INTERCEPT + sum(vals[f] * self._COEFS[f] for f in self.FEATURES)
        prob = 1.0 / (1.0 + pow(2.718281828, -z))
        return prob, vals
