from os import getenv

from sqlalchemy.orm import Session

from app.db.database import Base, engine, session_scope
from app.db.models import UserRow
from app.repositories.user_repository import find_user_by_username
from app.security import hash_password

DEMO_ACCOUNTS = (
    ("admin", "admin", "DEMO_ADMIN_PASSWORD"),
    ("viewer", "viewer", "DEMO_VIEWER_PASSWORD"),
)


def seed_users(session: Session) -> tuple[int, int]:
    pending = [
        (username, role, variable)
        for username, role, variable in DEMO_ACCOUNTS
        if find_user_by_username(session, username) is None
    ]
    for username, role, variable in pending:
        password = getenv(variable)
        if not password or not (12 <= len(password) <= 1024) or not password.strip():
            raise ValueError(f"Set {variable} to a password of 12–1024 characters in the local .env.")
        session.add(UserRow(username=username, role=role, hashed_password=hash_password(password)))
    return len(pending), len(DEMO_ACCOUNTS) - len(pending)


def main() -> None:
    Base.metadata.create_all(engine)
    try:
        with session_scope(write=True) as session:
            inserted, skipped = seed_users(session)
    except ValueError as error:
        raise SystemExit(str(error)) from None
    print(f"Demo users: inserted={inserted}, skipped={skipped}")


if __name__ == "__main__":
    main()
