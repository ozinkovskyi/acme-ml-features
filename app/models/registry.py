"""
Model registry — maps model name → loaded sklearn pipeline + feature spec.
Models are pickled artifacts under `models/<name>/<version>.pkl` that we
download from S3 at process start.
"""
from __future__ import annotations

from typing import Protocol

from .churn_risk_30d import ChurnRisk30d
from .workflow_recommendation import WorkflowRecommendation
from .pause_resolution_prediction import PauseResolutionPrediction


class Model(Protocol):
    async def predict(self, entity_id: str) -> tuple[float, dict[str, float]]: ...


_MODELS: dict[str, Model] = {
    "churn_risk_30d": ChurnRisk30d(),
    "workflow_recommendation": WorkflowRecommendation(),
    "pause_resolution_prediction": PauseResolutionPrediction(),
}


def get_model(name: str) -> Model | None:
    return _MODELS.get(name)
