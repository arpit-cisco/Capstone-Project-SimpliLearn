import argparse
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import engine, session_scope
from app.db.models import AlertRow, DeviceRow
from scripts.backup_sqlite import backup_sqlite

DEMO_ALERTS = (
    ("192.168.60.12", "[DEMO] Branch router connectivity lost.", 43),
    ("192.168.60.12", "[DEMO] Branch router connectivity restored and lost again.", 8),
    ("10.20.60.23", "[DEMO] Branch switch stopped responding.", 17),
    ("172.16.60.33", "[DEMO] Backup server went offline.", 28),
)


def manage_demo_alerts(session: Session, *, cleanup: bool = False) -> tuple[list[int], int]:
    ips = {ip for ip, _, _ in DEMO_ALERTS}
    by_ip = {}
    for device in session.scalars(
        select(DeviceRow).where(DeviceRow.ip_address.in_(ips)).order_by(DeviceRow.device_id)
    ):
        by_ip.setdefault(device.ip_address, device.device_id)
    if not cleanup and ips - by_ip.keys():
        raise ValueError("Run python -m scripts.seed_devices before seeding demo alerts.")

    updated_ids: list[int] = []
    skipped = 0
    now = datetime.now(UTC).replace(tzinfo=None)
    for ip_address, message, minutes in DEMO_ALERTS:
        device_id = by_ip.get(ip_address)
        existing = session.scalar(select(AlertRow).where(
            AlertRow.device_id == device_id, AlertRow.message == message,
        ))
        if cleanup and existing:
            updated_ids.append(existing.id)
            session.delete(existing)
        elif not cleanup and not existing:
            row = AlertRow(device_id=device_id, message=message, timestamp=now - timedelta(minutes=minutes))
            session.add(row)
            session.flush()
            updated_ids.append(row.id)
        else:
            skipped += 1
    return updated_ids, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage only the four NetPulse demo alerts.")
    parser.add_argument("--cleanup", action="store_true", help="Remove the four marked demo alerts.")
    options = parser.parse_args()
    try:
        backup = backup_sqlite(engine.url.database)
        print(f"Backed up SQLite to {backup}")
        with session_scope(write=True) as session:
            ids, skipped = manage_demo_alerts(session, cleanup=options.cleanup)
    except (ValueError, FileNotFoundError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Demo alerts: {'deleted' if options.cleanup else 'inserted'}={len(ids)}, skipped={skipped}, ids={ids}")


if __name__ == "__main__":
    main()
