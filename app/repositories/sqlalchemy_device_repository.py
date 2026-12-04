from datetime import UTC

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.models import AlertResponse, DeviceCreate, DeviceQuery, DeviceResponse, DeviceStatus


def device_response(row: DeviceRow) -> DeviceResponse:
    return DeviceResponse.model_validate(row, from_attributes=True)


def alert_response(row: AlertRow) -> AlertResponse:
    return AlertResponse(
        device_id=row.device_id,
        message=row.message,
        timestamp=row.timestamp.replace(tzinfo=UTC),
    )


class SQLAlchemyDeviceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        row = DeviceRow(**device.model_dump(mode="json"))
        self.session.add(row)
        return device_response(row)

    def list_devices(self, query: DeviceQuery | None = None) -> list[DeviceResponse]:
        statement = select(DeviceRow).order_by(DeviceRow.device_id)
        if query is not None:
            if query.status:
                statement = statement.where(DeviceRow.status == query.status)
            if query.device_type:
                statement = statement.where(DeviceRow.device_type == query.device_type)
            if query.search and (search := query.search.strip()):
                statement = statement.where(or_(
                    DeviceRow.name.icontains(search, autoescape=True),
                    DeviceRow.ip_address.icontains(search, autoescape=True),
                ))
            statement = statement.limit(query.page_size()).offset(query.offset)
        rows = self.session.scalars(statement)
        return [device_response(row) for row in rows]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        row = self.session.get(DeviceRow, device_id)
        return device_response(row) if row else None

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        row = self.session.get(DeviceRow, device_id)
        if row is None:
            raise LookupError(device_id)
        row.status = status
        return device_response(row)

    def save_alert(self, alert: AlertResponse) -> None:
        timestamp = alert.timestamp.astimezone(UTC).replace(tzinfo=None)
        self.session.add(AlertRow(device_id=alert.device_id, message=alert.message, timestamp=timestamp))

    def list_alerts(self) -> list[AlertResponse]:
        rows = self.session.scalars(select(AlertRow).order_by(AlertRow.id))
        return [alert_response(row) for row in rows]
