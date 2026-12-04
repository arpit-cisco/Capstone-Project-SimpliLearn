from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, Query

from app.auth import get_current_user, require_admin
from app.db.database import DatabaseSession
from app.logging_config import safe_device_id
from app.models import AlertResponse, DeviceCreate, DeviceQuery, DeviceResponse, DeviceSummary, ProbeResponse, StatusUpdate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe

router = APIRouter(tags=["inventory"], responses={401: {"description": "Authentication required"}})
read_access = [Depends(get_current_user)]
write_access = [Depends(require_admin)]
logger = structlog.get_logger("netpulse.routes")


def get_service(session: DatabaseSession) -> DeviceService:
    return DeviceService(SQLAlchemyDeviceRepository(session))


Service = Annotated[DeviceService, Depends(get_service)]


@router.post("/devices", response_model=DeviceResponse, status_code=201, dependencies=write_access,
             responses={403: {"description": "Administrator access required"}, 409: {"description": "Device already exists"}})
def register(device: DeviceCreate, service: Service) -> DeviceResponse:
    logger.info("device_registration_requested", device_id=safe_device_id(device.device_id))
    return service.register(device)


@router.get("/devices", response_model=list[DeviceResponse], dependencies=read_access)
def list_devices(service: Service, query: Annotated[DeviceQuery, Query()]) -> list[DeviceResponse]:
    return service.list_devices(query)


@router.get("/devices/summary", response_model=DeviceSummary, dependencies=read_access)
def summary(service: Service) -> dict:
    return service.get_device_summary()


@router.get("/devices/{device_id}", response_model=DeviceResponse, dependencies=read_access,
            responses={404: {"description": "Device was not found"}})
def get_device(device_id: str, service: Service) -> DeviceResponse:
    return service.get_device(device_id)


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse, dependencies=write_access,
              responses={403: {"description": "Administrator access required"}, 404: {"description": "Device was not found"}})
def update_status(device_id: str, update: StatusUpdate, service: Service) -> DeviceResponse:
    return service.update_status(device_id, update.status)


def get_probe_device(device_id: str, service: Service) -> DeviceResponse:
    return service.get_device(device_id)


@router.get("/devices/{device_id}/probe", response_model=ProbeResponse, dependencies=read_access,
            responses={404: {"description": "Device was not found"}})
async def probe(device: Annotated[DeviceResponse, Depends(get_probe_device)]) -> dict[str, str | bool]:
    return await simulate_device_probe(device.device_id)


@router.get("/alerts", response_model=list[AlertResponse], dependencies=read_access)
def list_alerts(service: Service) -> list[AlertResponse]:
    return service.list_alerts()
