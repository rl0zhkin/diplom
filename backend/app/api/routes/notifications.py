from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.schemas import (
    Notification,
    NotificationRule,
    NotificationRuleUpdate,
    User,
)

router = APIRouter()


@router.get("", response_model=list[Notification])
def list_notifications(user: User = Depends(get_current_user)) -> list[Notification]:
    """Return notification log of the current user (UC-10). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.get("/rules", response_model=list[NotificationRule])
def list_rules(user: User = Depends(get_current_user)) -> list[NotificationRule]:
    """Return notification rules (UC-10). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.patch("/rules/{rule_id}", response_model=NotificationRule)
def update_rule(
    rule_id: int,
    payload: NotificationRuleUpdate,
    user: User = Depends(get_current_user),
) -> NotificationRule:
    """Change notification rules (UC-10). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")
