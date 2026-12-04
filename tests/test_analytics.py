from datetime import datetime
import sqlite3

from sqlalchemy import select

from app.db.database import session_scope
from app.db.models import AlertRow
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.repositories.sqlite_analytics import read_analytics
from scripts.backup_sqlite import backup_sqlite
from scripts.seed_alerts import manage_demo_alerts
from scripts.seed_devices import seed


def test_empty_analytics(client):
    response = client.get("/analytics/devices")
    assert response.status_code == 200
    data = response.json()
    assert data["total_devices"] == data["online_count"] == data["offline_count"] == data["total_alerts"] == 0
    assert len(data["by_type"]) == 3
    assert all(row["online"] == row["offline"] == 0 for row in data["by_type"])
    assert data["alert_counts"] == data["repeated_alert_devices"] == data["latest_alerts"] == []


def test_analytics_joins_and_groups_seeded_alerts(client, factory):
    with session_scope(factory, write=True) as session:
        seed(SQLAlchemyDeviceRepository(session))
        ids, skipped = manage_demo_alerts(session)
        assert len(ids) == 4 and skipped == 0

    data = client.get("/analytics/devices").json()
    assert data["total_devices"] == 15
    assert data["online_count"] == 11 and data["offline_count"] == 4
    assert data["by_type"] == [
        {"device_type": "router", "online": 3, "offline": 2},
        {"device_type": "switch", "online": 4, "offline": 1},
        {"device_type": "server", "online": 4, "offline": 1},
    ]
    assert data["total_alerts"] == 4
    assert len(data["alert_counts"]) == 15
    assert sum(row["alert_count"] == 0 for row in data["alert_counts"]) == 12
    assert [row["alert_count"] for row in data["repeated_alert_devices"]] == [2]
    assert [row["id"] for row in data["latest_alerts"]] == ids[1:]
    assert all(row["timestamp"].endswith("Z") for row in data["latest_alerts"])


def test_latest_alert_uses_id_to_break_timestamp_tie(factory):
    with session_scope(factory, write=True) as session:
        seed(SQLAlchemyDeviceRepository(session))
        session.flush()
        sample = datetime(2026, 1, 1)
        for message in ("first", "second"):
            session.add(AlertRow(device_id="DEMO-RTR-02", message=message, timestamp=sample))
    with session_scope(factory) as session:
        result = read_analytics(session)
        assert [alert.message for alert in result.latest_alerts] == ["second"]


def test_demo_seed_and_cleanup_preserve_existing_records(factory, test_engine, tmp_path):
    with session_scope(factory, write=True) as session:
        seed(SQLAlchemyDeviceRepository(session))
        session.flush()
        session.add(AlertRow(device_id="DEMO-RTR-02", message="Real alert", timestamp=datetime(2026, 1, 1)))
    snapshot = backup_sqlite(test_engine.url.database, tmp_path / "backups")
    with sqlite3.connect(snapshot) as saved:
        assert saved.execute("SELECT count(*) FROM alerts").fetchone() == (1,)

    with session_scope(factory, write=True) as session:
        ids, _ = manage_demo_alerts(session)
        assert manage_demo_alerts(session) == ([], 4)
        assert manage_demo_alerts(session, cleanup=True) == (ids, 0)
        assert manage_demo_alerts(session, cleanup=True) == ([], 4)

    with session_scope(factory) as session:
        assert list(session.scalars(select(AlertRow.message))) == ["Real alert"]
        assert len(SQLAlchemyDeviceRepository(session).list_devices()) == 15
