from fastapi import APIRouter

# API Router
router = APIRouter(tags=["Health"])


@router.get("/health")
async def healthcheck():
    return {"status": "ok"}
