import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import AppException, NotFoundError
from app.core.logging_config import setup_logging

app = FastAPI(title=settings.app_name)

setup_logging()
logger = logging.getLogger(__name__)
logger.info("Logging initialized from external file")


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.message,
            "status_code": exc.status_code,
        },
    )


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/users/{user_id}")
async def get_user(user_id: int):
    user = None
    if user is None:
        raise NotFoundError(f"User {user_id} not found")
    return user
