from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from sqlalchemy import text

# API Router
router = APIRouter(tags=["Health"])


@router.get("/health")
async def healthcheck():
    return {"status": "ok"}

@router.get("/ready")
async def ready(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ready"}