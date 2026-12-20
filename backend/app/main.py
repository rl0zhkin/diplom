from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version=settings.version,
        openapi_url="/api/openapi.json",
        docs_url="/api/docs",
    )
    application.include_router(api_router, prefix="/api")
    return application


app = create_app()
