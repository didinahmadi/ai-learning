from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.config import Settings, get_settings
from app.db import DatabaseNotConfiguredError, DatabaseUnavailableError, check_database

router = APIRouter(prefix="/health", tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok"]


class DatabaseHealthResponse(BaseModel):
    status: Literal["ok", "schema_incomplete"]
    pgvector_version: str | None
    missing_tables: list[str]


@router.get("", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get(
    "/db",
    response_model=DatabaseHealthResponse,
    responses={503: {"description": "Database not configured or unreachable"}},
)
def database_health(settings: Settings = Depends(get_settings)) -> DatabaseHealthResponse:
    try:
        result = check_database(settings)
    except DatabaseNotConfiguredError:
        raise HTTPException(503, "Database is not configured (set DATABASE_URL)")
    except DatabaseUnavailableError as exc:
        raise HTTPException(503, str(exc))

    complete = result["pgvector_version"] is not None and not result["missing_tables"]
    return DatabaseHealthResponse(
        status="ok" if complete else "schema_incomplete", **result
    )
