from fastapi import APIRouter

from app.api.routes import (
    admin,
    analytics,
    auth,
    competitors,
    notifications,
    products,
    reports,
    reviews,
    trends,
)

api_router = APIRouter()


@api_router.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}


api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(competitors.router, prefix="/competitors", tags=["competitors"])
api_router.include_router(trends.router, prefix="/trends", tags=["trends"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
