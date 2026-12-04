import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.database import session_scope
from app.db.models import UserRow
from app.schemas import UserResponse


def test_user_profile_does_not_contain_password_fields(factory):
    with session_scope(factory, write=True) as session:
        session.add(UserRow(username="viewer", hashed_password="fixture-value", role="viewer"))
    with session_scope(factory) as session:
        user = session.scalar(select(UserRow))
        profile = UserResponse.model_validate(user).model_dump()
        assert set(profile) == {"username", "role", "created_at", "is_active"}
        assert profile["username"] == "viewer" and profile["is_active"]


def test_username_is_unique_and_role_constrained(factory):
    with session_scope(factory, write=True) as session:
        session.add(UserRow(username="viewer", hashed_password="fixture-value", role="viewer"))

    for username, role in (("viewer", "admin"), ("another-user", "unsupported")):
        with pytest.raises(IntegrityError):
            with session_scope(factory, write=True) as session:
                session.add(UserRow(username=username, hashed_password="fixture-value", role=role))


def test_demo_user_seed_is_idempotent(factory, monkeypatch):
    from secrets import token_urlsafe

    from app.repositories.user_repository import find_user_by_username
    from app.security import verify_password
    from scripts.seed_users import seed_users

    admin_password = token_urlsafe(24)
    viewer_password = token_urlsafe(24)
    monkeypatch.setenv("DEMO_ADMIN_PASSWORD", admin_password)
    monkeypatch.setenv("DEMO_VIEWER_PASSWORD", viewer_password)
    with session_scope(factory, write=True) as session:
        assert seed_users(session) == (2, 0)

    monkeypatch.delenv("DEMO_ADMIN_PASSWORD")
    monkeypatch.delenv("DEMO_VIEWER_PASSWORD")
    with session_scope(factory, write=True) as session:
        assert seed_users(session) == (0, 2)
        users = list(session.scalars(select(UserRow).order_by(UserRow.username)))
        assert [(user.username, user.role, user.is_active) for user in users] == [
            ("admin", "admin", True), ("viewer", "viewer", True),
        ]
        assert verify_password(admin_password, find_user_by_username(session, "admin").hashed_password)
        assert verify_password(viewer_password, find_user_by_username(session, "viewer").hashed_password)


def test_missing_demo_password_rolls_back_seed(factory, monkeypatch):
    from secrets import token_urlsafe

    from scripts.seed_users import seed_users

    monkeypatch.setenv("DEMO_ADMIN_PASSWORD", token_urlsafe(24))
    monkeypatch.delenv("DEMO_VIEWER_PASSWORD", raising=False)
    with pytest.raises(ValueError, match="DEMO_VIEWER_PASSWORD"):
        with session_scope(factory, write=True) as session:
            seed_users(session)
    with session_scope(factory) as session:
        assert list(session.scalars(select(UserRow))) == []
