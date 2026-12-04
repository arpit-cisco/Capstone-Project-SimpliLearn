import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService


@pytest.fixture
def service():
    return DeviceService(InMemoryDeviceRepository())


@pytest.fixture
def router_device():
    return DeviceCreate(device_id="RTR-101", name="Branch Router", device_type="router",
                        ip_address="192.168.10.1")


def test_registration(service, router_device):
    created = service.register(router_device)
    assert service.get_device(created.device_id) == created
    assert service.list_devices() == [created]


def test_duplicate_registration(service, router_device):
    service.register(router_device)
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(router_device)


def test_missing_device(service):
    with pytest.raises(DeviceNotFoundError):
        service.get_device("missing")


def test_initial_offline_registration_does_not_alert(service, router_device):
    service.register(router_device.model_copy(update={"status": "offline"}))
    assert service.list_alerts() == []


def test_offline_transition_creates_one_alert(service, router_device):
    service.register(router_device)
    service.update_status(router_device.device_id, "offline")
    alerts = service.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == router_device.device_id
    assert alerts[0].timestamp.utcoffset().total_seconds() == 0


def test_repeated_offline_update_does_not_alert_again(service, router_device):
    service.register(router_device)
    service.update_status(router_device.device_id, "offline")
    service.update_status(router_device.device_id, "offline")
    assert len(service.list_alerts()) == 1


def test_empty_summary(service):
    assert service.get_device_summary() == {
        "total_devices": 0, "online_count": 0, "offline_count": 0, "device_types": [],
    }


def test_populated_summary(service, router_device):
    service.register(router_device)
    service.register(router_device.model_copy(update={"device_id": "SW-102", "device_type": "switch"}))
    service.register(router_device.model_copy(update={"device_id": "RTR-103", "status": "offline"}))
    assert service.get_device_summary() == {
        "total_devices": 3, "online_count": 2, "offline_count": 1, "device_types": ["router", "switch"],
    }
