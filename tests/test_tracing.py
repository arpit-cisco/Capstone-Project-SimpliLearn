import json
from io import StringIO

import pytest
import structlog

from app.logging_config import configure_logging
from app.middleware.request_id import SAFE_IDENTIFIER


@pytest.fixture
def logs(monkeypatch):
    import logging

    configure_logging()
    output = StringIO()
    monkeypatch.setattr(logging.getLogger("netpulse").handlers[0], "stream", output)
    return output


@pytest.mark.parametrize("supplied, retained", [(None, False), ("lab-trace-401", True), ("bad value", False)])
def test_request_id(client, supplied, retained):
    response = client.get("/health", headers={"X-Request-ID": supplied} if supplied else {})
    assert response.status_code == 200
    request_id = response.headers["X-Request-ID"]
    assert SAFE_IDENTIFIER.fullmatch(request_id)
    assert (request_id == supplied) == retained


def test_correlated_transition(client, device_json, logs):
    assert client.post("/devices", json=device_json).status_code == 201
    for _ in range(2):
        response = client.patch("/devices/RTR-101/status", json={"status": "offline"},
                                headers={"X-Request-ID": "lab-trace-401"})
        assert response.status_code == 200
        assert response.headers["X-Request-ID"] == "lab-trace-401"
    assert len(client.get("/alerts").json()) == 1
    events = [json.loads(line) for line in logs.getvalue().splitlines()]
    traced = [event for event in events if event["request_id"] == "lab-trace-401"]
    assert [event["event"] for event in traced] == [
        "device_status_changed", "offline_alert_created", "request_completed", "request_completed",
    ]
    assert all(event["timestamp"] and event["level"] == "info" for event in traced)
    assert traced[-1]["path"] == "/devices/{device_id}/status"


def test_rendered_redaction(logs):
    structlog.get_logger("netpulse.test").info("redaction", ToKeN="DEMO-DO-NOT-USE", device_id="RTR-TEST")
    event = json.loads(logs.getvalue())
    assert event["ToKeN"] == "***"
    assert event["device_id"] == "RTR-TEST"
    assert "DEMO-DO-NOT-USE" not in logs.getvalue()


def test_domain_errors_preserve_status_and_warn_once(client, device_json, logs):
    assert client.post("/devices", json=device_json).status_code == 201
    assert client.post("/devices", json=device_json).status_code == 409
    assert client.get("/devices/missing").status_code == 404
    events = [json.loads(line) for line in logs.getvalue().splitlines()]
    warnings = [event for event in events if event["level"] == "warning"]
    assert [event["error_type"] for event in warnings] == ["DeviceAlreadyExistsError", "DeviceNotFoundError"]
