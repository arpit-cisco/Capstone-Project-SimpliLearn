import pytest

from app.db.database import session_scope
from app.models import DeviceCreate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService


def get_service(session):
    return DeviceService(SQLAlchemyDeviceRepository(session))


@pytest.fixture
def saved_device(factory):
    device = DeviceCreate(device_id="RTR-101", name="Branch", device_type="router", ip_address="192.0.2.1")
    with session_scope(factory, write=True) as session:
        get_service(session).register(device)
    return device


def test_persistence_and_offline_transition(factory, saved_device):
    with session_scope(factory, write=True) as session:
        service = get_service(session)
        assert service.get_device(saved_device.device_id).status == "online"
        assert service.get_device_summary()["online_count"] == 1
        service.update_status(saved_device.device_id, "offline")

    with session_scope(factory, write=True) as session:
        service = get_service(session)
        service.update_status(saved_device.device_id, "offline")
        assert service.get_device_summary()["offline_count"] == 1
        assert len(service.list_alerts()) == 1


def test_status_and_alert_roll_back_together(factory, saved_device):
    with pytest.raises(RuntimeError, match="test failure"):
        with session_scope(factory, write=True) as session:
            get_service(session).update_status(saved_device.device_id, "offline")
            session.flush()
            raise RuntimeError("test failure")

    with session_scope(factory) as session:
        service = get_service(session)
        assert service.get_device(saved_device.device_id).status == "online"
        assert service.list_alerts() == []


def test_persistent_domain_errors(factory, saved_device):
    with session_scope(factory) as session:
        service = get_service(session)
        with pytest.raises(DeviceAlreadyExistsError):
            service.register(saved_device)
        with pytest.raises(DeviceNotFoundError):
            service.get_device("missing")
