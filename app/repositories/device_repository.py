from app.models import AlertResponse, DeviceCreate, DeviceQuery, DeviceResponse, DeviceStatus


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        stored = DeviceResponse.model_validate(device.model_dump())
        self._devices[device.device_id] = stored
        return stored.model_copy()

    def list_devices(self, query: DeviceQuery | None = None) -> list[DeviceResponse]:
        devices = sorted(self._devices.values(), key=lambda item: item.device_id)
        if query:
            search = (query.search or "").strip().casefold()
            devices = [
                device for device in devices
                if (not query.status or device.status == query.status)
                and (not query.device_type or device.device_type == query.device_type)
                and (search in device.name.casefold() or search in str(device.ip_address))
            ]
            start = query.offset or 0
            limit = query.page_size()
            devices = devices[start:None if limit is None else start + limit]
        return [device.model_copy() for device in devices]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        device = self._devices.get(device_id)
        return device.model_copy() if device else None

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        device = self._devices[device_id]
        device.status = status
        return device.model_copy()

    def save_alert(self, alert: AlertResponse) -> None:
        self._alerts.append(alert.model_copy())

    def list_alerts(self) -> list[AlertResponse]:
        return [alert.model_copy() for alert in self._alerts]
