from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (registra la tabla en Base.metadata)
from app.config import settings
from app.database import Base, engine
from app.routers import estudiantes


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Microservicio de gestión de estudiantes de la Universidad "
        "Tecnológica XYZ."
    ),
    lifespan=lifespan,
)

app.include_router(estudiantes.router, prefix="/api")


@app.get("/", tags=["General"])
def root() -> dict[str, str]:
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
    }


@app.get("/health", tags=["General"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}
