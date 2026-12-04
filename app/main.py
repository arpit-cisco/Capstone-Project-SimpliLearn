from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.db.database import Base, engine
from app.logging_config import configure_logging, safe_device_id
from app.middleware.request_id import RequestTracingMiddleware
from app.routes.analytics import router as analytics_router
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



@app.exception_handler(Exception)
async def unexpected_error(request: Request, _error: Exception) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None)
    headers = {"X-Request-ID": request_id} if request_id else {}
    return JSONResponse({"detail": "Internal server error."}, status_code=500, headers=headers)
