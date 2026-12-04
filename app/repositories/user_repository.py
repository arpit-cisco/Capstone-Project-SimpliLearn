from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import UserRow


def find_user_by_username(session: Session, username: str) -> UserRow | None:
    return session.scalar(select(UserRow).where(UserRow.username == username))


def find_user_by_id(session: Session, user_id: str) -> UserRow | None:
    return session.get(UserRow, user_id)
