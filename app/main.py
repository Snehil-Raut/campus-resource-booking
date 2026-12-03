import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.logging_config import setup_logging
from app.routers import health, rooms  # Import router file

app = FastAPI(title=settings.app_name)

setup_logging()
logger = logging.getLogger(__name__)
logger.info("Logging initialized from external file")


# Devloper raises this error
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.message,
            "status_code": exc.status_code,
        },
    )


# FastAPI raises this error automatically
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):

    details = []
    for error in exc.errors():
        details.append(
            {
                "field": error["loc"][-1],
                "message": error["msg"],
            }
        )

    return JSONResponse(
        status_code=422,
        content={
            "error": "Invalid request data",
            "status_code": 422,
            "details": details,
        },
    )


@app.get("/")
async def root():
    return {"message": "Hello World"}


app.include_router(health.router)
app.include_router(rooms.router)
