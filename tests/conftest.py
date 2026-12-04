import pytest
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, make_engine
from app.db import models  # noqa: F401


@pytest.fixture
def test_engine(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def factory(test_engine):
    return sessionmaker(test_engine)


@pytest.fixture
def client(test_engine, factory, monkeypatch):
    from fastapi import Request
    from fastapi.testclient import TestClient

    from app.db.database import get_session, session_scope
    from app.main import app

    def override(request: Request):
        with session_scope(factory, write=request.method in {"POST", "PATCH"}) as session:
            yield session

    monkeypatch.setattr("app.main.engine", test_engine)
    app.dependency_overrides[get_session] = override
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def device_json():
    return {
        "device_id": "RTR-101", "name": "Branch Router", "device_type": "router",
        "ip_address": "192.168.10.1",
    }
