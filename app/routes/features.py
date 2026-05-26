from fastapi import APIRouter, HTTPException

from ..lib.feature_store import store

router = APIRouter(prefix="/features", tags=["features"])


@router.get("/{feature_name}")
async def get_feature(feature_name: str, entity_id: str) -> dict[str, object]:
    value = await store.get(feature_name, entity_id)
    if value is None:
        raise HTTPException(status_code=404, detail=f"feature missing for {entity_id}")
    return {"feature": feature_name, "entity_id": entity_id, "value": value}


@router.get("")
async def list_features() -> list[dict[str, str]]:
    return store.registry()
