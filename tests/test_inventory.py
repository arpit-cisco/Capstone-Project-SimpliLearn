import pytest

from app.db.database import session_scope
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from scripts.seed_devices import seed


def test_idempotent_seed_keeps_existing_device(client, device_json, factory):
    assert client.post("/devices", json=device_json).status_code == 201
    for expected in ((15, 0), (0, 15)):
        with session_scope(factory, write=True) as session:
            assert seed(SQLAlchemyDeviceRepository(session)) == expected
    response = client.get("/devices")
    assert response.status_code == 200
    assert len(response.json()) == 16
    assert client.get("/devices/RTR-101").json()["name"] == "Branch Router"


@pytest.fixture
def inventory(client, factory):
    with session_scope(factory, write=True) as session:
        seed(SQLAlchemyDeviceRepository(session))
    return client


def test_search_and_filters_compose(inventory):
    assert [row["name"] for row in inventory.get(
        "/devices", params={"status": "offline", "device_type": "router", "search": "branch"}
    ).json()] == ["Branch-Router-02"]
    assert len(inventory.get("/devices", params={"search": "172.16.60"}).json()) == 5
    assert inventory.get("/devices", params={"search": "%"}).json() == []
    assert inventory.get("/devices", params={"search": "NoSuchDevice"}).json() == []


def test_pagination_orders_and_preserves_list_contract(inventory):
    rows = inventory.get("/devices").json()
    assert len(rows) == 15
    assert [row["device_id"] for row in rows] == sorted(row["device_id"] for row in rows)
    assert inventory.get("/devices?limit=5&offset=5").json() == rows[5:10]
    assert inventory.get("/devices?offset=5").json() == rows[5:]


@pytest.mark.parametrize("query", ["limit=0", "limit=101", "offset=-1"])
def test_invalid_page_is_unprocessable(inventory, query):
    assert inventory.get(f"/devices?{query}").status_code == 422


@pytest.mark.parametrize("changes", [
    {"name": " "}, {"device_type": "other"}, {"ip_address": "192.168.1.999"},
])
def test_registration_validation(client, device_json, changes):
    assert client.post("/devices", json={**device_json, **changes}).status_code == 422
    assert client.get("/devices").json() == []
