from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import require_role
from app.schemas import (
    Marketplace,
    MarketplaceCreate,
    MonitoringRule,
    MonitoringRuleUpdate,
    Product,
    ProductCreate,
    Role,
    User,
    UserCreate,
    UserUpdate,
)

router = APIRouter()
admin_only = [Depends(require_role(Role.ADMIN))]


# --- Users (UC-8) ---
@router.get("/users", response_model=list[User], dependencies=admin_only)
def list_users() -> list[User]:
    """List users (UC-8). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.post("/users", response_model=User, status_code=status.HTTP_201_CREATED, dependencies=admin_only)
def create_user(payload: UserCreate) -> User:
    """Create a user (UC-8). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.patch("/users/{user_id}", response_model=User, dependencies=admin_only)
def update_user(user_id: int, payload: UserUpdate) -> User:
    """Change role, block or unblock a user (UC-8). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


# --- Data sources and monitoring rules (UC-7) ---
@router.get("/marketplaces", response_model=list[Marketplace], dependencies=admin_only)
def list_marketplaces() -> list[Marketplace]:
    """List marketplaces (UC-7). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.post(
    "/marketplaces",
    response_model=Marketplace,
    status_code=status.HTTP_201_CREATED,
    dependencies=admin_only,
)
def create_marketplace(payload: MarketplaceCreate) -> Marketplace:
    """Add a marketplace as a data source (UC-7). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.get("/products", response_model=list[Product], dependencies=admin_only)
def list_products() -> list[Product]:
    """List own products and competitors (UC-7). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.post(
    "/products",
    response_model=Product,
    status_code=status.HTTP_201_CREATED,
    dependencies=admin_only,
)
def create_product(payload: ProductCreate) -> Product:
    """Add an own product or a competitor (UC-7). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.get("/monitoring-rules", response_model=list[MonitoringRule], dependencies=admin_only)
def list_monitoring_rules() -> list[MonitoringRule]:
    """List monitoring rules (UC-7). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.patch("/monitoring-rules/{rule_id}", response_model=MonitoringRule, dependencies=admin_only)
def update_monitoring_rule(rule_id: int, payload: MonitoringRuleUpdate) -> MonitoringRule:
    """Change a monitoring rule (UC-7). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")
