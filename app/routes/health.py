from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.schemas import HealthResponse

router = APIRouter(tags=["系统"])


@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)) -> Any:
    try:
        db.execute(text("SELECT 1"))
        return HealthResponse(
            status="healthy",
            timestamp=datetime.utcnow()
        )
    except Exception:
        return HealthResponse(
            status="unhealthy",
            timestamp=datetime.utcnow()
        )
