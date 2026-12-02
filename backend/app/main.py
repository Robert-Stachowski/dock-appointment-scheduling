from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import AppException
from app.routers import carrier

app = FastAPI()

app.include_router(carrier.router)


STATUS_MAP = {"DUPLICATE": 409}


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=STATUS_MAP.get(exc.error_code, 500),
        content={"error": exc.error_code, "message": exc.message, "field": exc.field},
    )
