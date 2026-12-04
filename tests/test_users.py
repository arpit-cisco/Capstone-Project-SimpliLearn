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
