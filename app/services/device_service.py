import structlog

from app.events import create_offline_alert
from app.logging_config import safe_device_id
from app.models import AlertResponse, DeviceCreate, DeviceQuery, DeviceResponse, DeviceStatus
from app.repositories.contracts import DeviceRepository


logger = structlog.get_logger("netpulse.devices")


class DeviceError(Exception):
    def __init__(self, device_id: str) -> None:
        self.device_id = device_id
        super().__init__(f"Device {device_id} {self.reason}.")


class DeviceAlreadyExistsError(DeviceError):
    reason = "already exists"


class DeviceNotFoundError(DeviceError):
    reason = "was not found"


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def register(self, device: DeviceCreate) -> DeviceResponse:
        if self.repository.get_device(device.device_id):
            raise DeviceAlreadyExistsError(device.device_id)
        created = self.repository.add_device(device)
        logger.info("device_registered", device_id=safe_device_id(created.device_id))
        return created

    def list_devices(self, query: DeviceQuery | None = None) -> list[DeviceResponse]:
        return self.repository.list_devices(query)

    def get_device(self, device_id: str) -> DeviceResponse:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        previous = self.get_device(device_id)
        current = self.repository.update_status(device_id, status)
        if previous.status != status:
            logger.info("device_status_changed", device_id=safe_device_id(device_id),
                        previous_status=previous.status, status=status)
        if previous.status == "online" and status == "offline":
            create_offline_alert(self.repository, device_id)
        return current

    def list_alerts(self) -> list[AlertResponse]:
        return self.repository.list_alerts()

    def get_device_summary(self) -> dict:
        devices = self.repository.list_devices()
        counts = {"online": 0, "offline": 0}
        device_types = set()
        for device in devices:
            counts[device.status] += 1
            device_types.add(device.device_type)
        return {
            "total_devices": len(devices),
            "online_count": counts["online"],
            "offline_count": counts["offline"],
            "device_types": sorted(device_types),
        }
