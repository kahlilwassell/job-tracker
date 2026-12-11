from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.auth import DbSession
from app.config import get_settings
from app.routers import applications
from app.schemas import Health


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Job Tracker API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(applications.router)

    @app.get("/health/live", tags=["meta"])
    def liveness() -> dict[str, str]:
        """Process is up. Used as the Lambda Web Adapter readiness check (no DB call)."""
        return {"status": "ok"}

    @app.get("/health", response_model=Health, tags=["meta"])
    def health(session: DbSession) -> Health:
        """Process is up and the database answers."""
        session.execute(text("SELECT 1"))
        return Health(status="ok", database="ok")

    return app


app = create_app()
