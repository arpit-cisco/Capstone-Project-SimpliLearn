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
def anonymous_client(test_engine, factory, monkeypatch):
    from fastapi import Request
    from fastapi.testclient import TestClient

    from app.db.database import get_session, session_scope
    from app.main import app

    def override(request: Request):
        device_write = request.method in {"POST", "PATCH"} and request.url.path.startswith("/devices")
        with session_scope(factory, write=device_write) as session:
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



@pytest.fixture(scope="session")
def sample_passwords():
    from secrets import token_urlsafe

    from app.security import hash_password

    return {role: (password := token_urlsafe(24), hash_password(password)) for role in ("admin", "viewer")}


@pytest.fixture
def account_passwords(factory, sample_passwords):
    from app.db.database import session_scope
    from app.db.models import UserRow

    with session_scope(factory, write=True) as session:
        for role, (_password, encoded) in sample_passwords.items():
            session.add(UserRow(username=role, role=role, hashed_password=encoded))
    return {role: password for role, (password, _) in sample_passwords.items()}


@pytest.fixture
def client(anonymous_client, account_passwords):
    login = anonymous_client.post("/auth/login", json={
        "username": "admin", "password": account_passwords["admin"],
    })
    assert login.status_code == 200
    anonymous_client.headers["Authorization"] = f"Bearer {login.json()['access_token']}"
    return anonymous_client
