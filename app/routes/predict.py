from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..models.registry import get_model

router = APIRouter(prefix="/predict", tags=["predict"])


class PredictRequest(BaseModel):
    user_id: str | None = None
    org_id: str | None = None
    workflow_id: str | None = None


class PredictResponse(BaseModel):
    model: str
    score: float
    feature_values: dict[str, float]


@router.post("/{model_name}", response_model=PredictResponse)
async def predict(model_name: str, req: PredictRequest) -> PredictResponse:
    model = get_model(model_name)
    if model is None:
        raise HTTPException(status_code=404, detail=f"unknown model: {model_name}")

    entity_id = req.user_id or req.org_id or req.workflow_id
    if entity_id is None:
        raise HTTPException(status_code=400, detail="provide user_id, org_id, or workflow_id")

    score, feature_values = await model.predict(entity_id)
    return PredictResponse(model=model_name, score=score, feature_values=feature_values)
