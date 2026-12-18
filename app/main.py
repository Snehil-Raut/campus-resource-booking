import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.logging_config import setup_logging
from app.routers import audit_logs, auth, bookings, health, rooms

app = FastAPI(title=settings.app_name)

setup_logging()
logger = logging.getLogger(__name__)
logger.info("Logging initialized from external file")


# Developer raises this error
# This is the error occurs when there is any issue inside the app.
# eg: room not found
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
# Gives user a clean error msg when data is invalid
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
app.include_router(bookings.router)
app.include_router(auth.router)
app.include_router(audit_logs.router)
