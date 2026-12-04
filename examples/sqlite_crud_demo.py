from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy.orm import sessionmaker

from app.db.database import Base, make_engine, session_scope
from app.db.models import DeviceRow
from app.models import DeviceCreate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


def main() -> None:
    with TemporaryDirectory() as directory:
        engine = make_engine(f"sqlite:///{Path(directory) / 'crud.db'}")
        try:
            Base.metadata.create_all(engine)
            factory = sessionmaker(engine)
            device = DeviceCreate(device_id="CRUD-01", name="CRUD Demo", device_type="server",
                                  ip_address="192.0.2.1")
            with session_scope(factory, write=True) as session:
                service = DeviceService(SQLAlchemyDeviceRepository(session))
                print(f"Create: {service.register(device).device_id}")
            with session_scope(factory, write=True) as session:
                service = DeviceService(SQLAlchemyDeviceRepository(session))
                print(f"Read: {service.get_device(device.device_id).name}")
                print(f"Update: {service.update_status(device.device_id, 'offline').status}")
            with session_scope(factory, write=True) as session:
                row = session.get(DeviceRow, device.device_id)
                for alert in SQLAlchemyDeviceRepository(session).list_alerts():
                    print(f"Recorded alert: {alert.message}")
                # This learner example uses its own disposable database.
                row.status = "online"
                print("Delete: removing a second sample with Session.delete()")
                disposable = DeviceRow(device_id="CRUD-DELETE", name="Disposable", device_type="server",
                                       ip_address="192.0.2.2", status="online")
                session.add(disposable)
                session.flush()
                session.delete(disposable)
            with session_scope(factory) as session:
                assert session.get(DeviceRow, "CRUD-DELETE") is None
                print("Verified deletion in a new session.")
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()
