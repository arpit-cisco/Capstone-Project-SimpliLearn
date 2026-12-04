from uuid import uuid4

from app.db.database import Base, engine, session_scope
from app.models import DeviceCreate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository

DEMO_DEVICES = (
    ("DEMO-RTR-01", "Cisco-Core-Router-01", "router", "192.168.60.11", "online"),
    ("DEMO-RTR-02", "Branch-Router-02", "router", "192.168.60.12", "offline"),
    ("DEMO-RTR-03", "Office-Router-03", "router", "192.168.60.13", "online"),
    ("DEMO-RTR-04", "Edge-Router-04", "router", "192.168.60.14", "online"),
    ("DEMO-RTR-05", "Lab-Router-05", "router", "192.168.60.15", "offline"),
    ("DEMO-SW-01", "Cisco-Edge-Switch-01", "switch", "10.20.60.21", "online"),
    ("DEMO-SW-02", "Floor-Switch-02", "switch", "10.20.60.22", "online"),
    ("DEMO-SW-03", "Branch-Switch-03", "switch", "10.20.60.23", "offline"),
    ("DEMO-SW-04", "Lab-Switch-04", "switch", "10.20.60.24", "online"),
    ("DEMO-SW-05", "Access-Switch-05", "switch", "10.20.60.25", "online"),
    ("DEMO-SRV-01", "App-Server-01", "server", "172.16.60.31", "online"),
    ("DEMO-SRV-02", "Database-Server-02", "server", "172.16.60.32", "online"),
    ("DEMO-SRV-03", "Backup-Server-03", "server", "172.16.60.33", "offline"),
    ("DEMO-SRV-04", "File-Server-04", "server", "172.16.60.34", "online"),
    ("DEMO-SRV-05", "Monitoring-Server-05", "server", "172.16.60.35", "online"),
)


def seed(repository: SQLAlchemyDeviceRepository) -> tuple[int, int]:
    existing = repository.list_devices()
    claimed_ips = {str(device.ip_address) for device in existing}
    claimed_ids = {device.device_id for device in existing}
    inserted = 0
    for device_id, name, device_type, ip_address, status in DEMO_DEVICES:
        if ip_address in claimed_ips:
            continue
        if device_id in claimed_ids:
            device_id = uuid4().hex
        repository.add_device(DeviceCreate(device_id=device_id, name=name, device_type=device_type,
                                           ip_address=ip_address, status=status))
        inserted += 1
    return inserted, len(DEMO_DEVICES) - inserted


def main() -> None:
    Base.metadata.create_all(engine)
    with session_scope(write=True) as session:
        inserted, skipped = seed(SQLAlchemyDeviceRepository(session))
    print(f"Demo devices: inserted={inserted}, skipped={skipped}")


if __name__ == "__main__":
    main()
