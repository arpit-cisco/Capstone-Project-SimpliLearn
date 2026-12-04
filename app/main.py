from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routes.devices import router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError

app = FastAPI(title="NetPulse")
app.include_router(router)


@app.exception_handler(DeviceAlreadyExistsError)
async def duplicate_device(_request: Request, error: DeviceAlreadyExistsError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=409)


@app.exception_handler(DeviceNotFoundError)
async def missing_device(_request: Request, error: DeviceNotFoundError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=404)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
