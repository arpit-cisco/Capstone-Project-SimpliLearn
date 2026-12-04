from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.db.database import DatabaseSession
from app.db.models import UserRow
from app.repositories.user_repository import find_user_by_id
from app.security import read_access_token

bearer = HTTPBearer(auto_error=False)


def auth_required() -> HTTPException:
    return HTTPException(401, "Invalid credentials or session.", headers={"WWW-Authenticate": "Bearer"})


def get_current_user(
    session: DatabaseSession,
    credential: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> UserRow:
    if credential is None or (user_id := read_access_token(credential.credentials)) is None:
        raise auth_required()
    user = find_user_by_id(session, user_id)
    if user is None or not user.is_active:
        raise auth_required()
    return user


CurrentUser = Annotated[UserRow, Depends(get_current_user)]


def require_admin(user: CurrentUser) -> None:
    if user.role != "admin":
        raise HTTPException(403, "Administrator access is required.")
