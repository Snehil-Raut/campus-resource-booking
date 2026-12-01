from fastapi import APIRouter

# API Router
router = APIRouter(tags=["Health"])


@router.get("/health")
async def HealthCheck():
    return {"status": "ok"}
