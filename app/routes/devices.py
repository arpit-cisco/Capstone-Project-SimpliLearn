from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService

router = APIRouter()
repository = InMemoryDeviceRepository()


def get_service() -> DeviceService:
    return DeviceService(repository)


Service = Annotated[DeviceService, Depends(get_service)]


@router.post("/devices", response_model=DeviceResponse, status_code=201,
             responses={409: {"description": "Device already exists"}})
def register(device: DeviceCreate, service: Service) -> DeviceResponse:
    try:
        return service.register(device)
    except DeviceAlreadyExistsError as error:
        raise HTTPException(409, str(error)) from error


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: Service) -> list[DeviceResponse]:
    return service.list_devices()


@router.get("/devices/{device_id}", response_model=DeviceResponse,
            responses={404: {"description": "Device was not found"}})
def get_device(device_id: str, service: Service) -> DeviceResponse:
    try:
        return service.get_device(device_id)
    except DeviceNotFoundError as error:
        raise HTTPException(404, str(error)) from error


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse,
              responses={404: {"description": "Device was not found"}})
def update_status(device_id: str, update: StatusUpdate, service: Service) -> DeviceResponse:
    try:
        return service.update_status(device_id, update.status)
    except DeviceNotFoundError as error:
        raise HTTPException(404, str(error)) from error


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: Service) -> list[AlertResponse]:
    return service.list_alerts()
