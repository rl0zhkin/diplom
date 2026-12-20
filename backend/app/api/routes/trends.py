from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.schemas import Anomaly, Trend, User

router = APIRouter()


@router.get("", response_model=list[Trend])
def list_trends(
    product_id: int | None = None,
    user: User = Depends(get_current_user),
) -> list[Trend]:
    """List detected trends (UC-5). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.get("/anomalies", response_model=list[Anomaly])
def list_anomalies(
    product_id: int | None = None,
    user: User = Depends(get_current_user),
) -> list[Anomaly]:
    """List anomalies found by thresholds (UC-5). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")
