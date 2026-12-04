from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import CORS_ORIGINS
from app.db.database import Base, engine
from app.logging_config import configure_logging, safe_device_id
from app.middleware.request_id import SECURITY_HEADERS, RequestTracingMiddleware
from app.routes.analytics import router as analytics_router
from app.routes.auth import router as auth_router
from app.routes.devices import router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError

logger = structlog.get_logger("netpulse.errors")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    configure_logging()
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="NetPulse", lifespan=lifespan)
app.include_router(router)
app.include_router(analytics_router)
app.include_router(auth_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(CORS_ORIGINS),
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    expose_headers=["X-Request-ID"],
)
app.add_middleware(RequestTracingMiddleware)


@app.exception_handler(DeviceAlreadyExistsError)
async def duplicate_device(_request: Request, error: DeviceAlreadyExistsError) -> JSONResponse:
    logger.warning("device_request_rejected", error_type=type(error).__name__,
                   device_id=safe_device_id(error.device_id))
    return JSONResponse({"detail": str(error)}, status_code=409)


@app.exception_handler(DeviceNotFoundError)
async def missing_device(_request: Request, error: DeviceNotFoundError) -> JSONResponse:
    logger.warning("device_request_rejected", error_type=type(error).__name__,
                   device_id=safe_device_id(error.device_id))
    return JSONResponse({"detail": str(error)}, status_code=404)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}



@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, error: RequestValidationError) -> JSONResponse:
    detail = [
        {key: item[key] for key in ("loc", "msg", "type")}
        for item in error.errors()
    ]
    return JSONResponse({"detail": detail}, status_code=422)


@app.exception_handler(Exception)
async def unexpected_error(request: Request, _error: Exception) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None)
    headers = {**SECURITY_HEADERS, **({"X-Request-ID": request_id} if request_id else {})}
    return JSONResponse({"detail": "Internal server error."}, status_code=500, headers=headers)
