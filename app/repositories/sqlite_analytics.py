from datetime import UTC

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.models import AlertAnalytics, AlertCount, DeviceAnalytics, DeviceType, TypeCounts

DEVICE_TYPES: tuple[DeviceType, ...] = ("router", "switch", "server")


def device_distribution_query():
    return (
        select(DeviceRow.device_type, DeviceRow.status, func.count())
        .where(and_(
            DeviceRow.device_type.in_(DEVICE_TYPES),
            or_(DeviceRow.status == "online", DeviceRow.status == "offline"),
        ))
        .group_by(DeviceRow.device_type, DeviceRow.status)
    )


def alert_counts_query(*, repeated: bool = False):
    count = func.count(AlertRow.id).label("alert_count")
    statement = (
        select(DeviceRow.device_id, DeviceRow.name, count)
        .join(AlertRow, AlertRow.device_id == DeviceRow.device_id, isouter=not repeated)
        .group_by(DeviceRow.device_id, DeviceRow.name)
    )
    if repeated:
        return statement.having(count > 1).order_by(count.desc(), DeviceRow.device_id)
    return statement.order_by(DeviceRow.device_id)


def latest_alerts_query():
    latest = select(
        AlertRow.id, AlertRow.device_id, AlertRow.message, AlertRow.timestamp,
        func.row_number().over(
            partition_by=AlertRow.device_id,
            order_by=(AlertRow.timestamp.desc(), AlertRow.id.desc()),
        ).label("position"),
    ).subquery()
    return (
        select(latest.c.id, latest.c.device_id, DeviceRow.name, latest.c.message, latest.c.timestamp)
        .join(DeviceRow, DeviceRow.device_id == latest.c.device_id)
        .where(latest.c.position == 1)
        .order_by(latest.c.timestamp.desc(), latest.c.id.desc())
        .limit(5)
    )


def read_analytics(session: Session) -> DeviceAnalytics:
    distribution = {(kind, status): count for kind, status, count in session.execute(device_distribution_query())}
    by_type = [
        TypeCounts(device_type=kind, online=distribution.get((kind, "online"), 0),
                   offline=distribution.get((kind, "offline"), 0))
        for kind in DEVICE_TYPES
    ]
    online = sum(item.online for item in by_type)
    offline = sum(item.offline for item in by_type)

    def alert_counts(*, repeated: bool) -> list[AlertCount]:
        return [
            AlertCount(device_id=device_id, device_name=name, alert_count=count)
            for device_id, name, count in session.execute(alert_counts_query(repeated=repeated))
        ]

    counts = alert_counts(repeated=False)
    return DeviceAnalytics(
        total_devices=online + offline, online_count=online, offline_count=offline,
        by_type=by_type, total_alerts=sum(row.alert_count for row in counts),
        alert_counts=counts, repeated_alert_devices=alert_counts(repeated=True),
        latest_alerts=[
            AlertAnalytics(id=alert_id, device_id=device_id, device_name=name, message=message,
                           timestamp=timestamp.replace(tzinfo=UTC))
            for alert_id, device_id, name, message, timestamp in session.execute(latest_alerts_query())
        ],
    )
