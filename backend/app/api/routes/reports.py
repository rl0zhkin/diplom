from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.schemas import ReportInfo, ReportRequest, User

router = APIRouter()


@router.post("", response_model=ReportInfo, status_code=status.HTTP_201_CREATED)
def create_report(
    payload: ReportRequest,
    user: User = Depends(get_current_user),
) -> ReportInfo:
    """Build a report in CSV, Excel or PDF (UC-13). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.get("/{report_id}/download", response_model=None)
def download_report(
    report_id: int,
    user: User = Depends(get_current_user),
) -> None:
    """Download a ready report file (UC-13). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")
