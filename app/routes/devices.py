from typing import Annotated

from fastapi import APIRouter, Depends

from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceSummary, ProbeResponse, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe

router = APIRouter()
repository = InMemoryDeviceRepository()


def get_service() -> DeviceService:
    return DeviceService(repository)


Service = Annotated[DeviceService, Depends(get_service)]


@router.post("/devices", response_model=DeviceResponse, status_code=201,
             responses={409: {"description": "Device already exists"}})
def register(device: DeviceCreate, service: Service) -> DeviceResponse:
    return service.register(device)


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: Service) -> list[DeviceResponse]:
    return service.list_devices()


@router.get("/devices/summary", response_model=DeviceSummary)
def summary(service: Service) -> dict:
    return service.get_device_summary()


@router.get("/devices/{device_id}", response_model=DeviceResponse,
            responses={404: {"description": "Device was not found"}})
def get_device(device_id: str, service: Service) -> DeviceResponse:
    return service.get_device(device_id)


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse,
              responses={404: {"description": "Device was not found"}})
def update_status(device_id: str, update: StatusUpdate, service: Service) -> DeviceResponse:
    return service.update_status(device_id, update.status)


@router.get("/devices/{device_id}/probe", response_model=ProbeResponse,
            responses={404: {"description": "Device was not found"}})
async def probe(device_id: str, service: Service) -> dict[str, str | bool]:
    service.get_device(device_id)
    return await simulate_device_probe(device_id)


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: Service) -> list[AlertResponse]:
    return service.list_alerts()
