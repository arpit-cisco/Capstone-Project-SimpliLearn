from datetime import UTC

from fastapi import APIRouter, Response

from app.auth import CurrentUser, auth_required
from app.db.database import DatabaseSession
from app.repositories.user_repository import find_user_by_username
from app.schemas import LoginRequest, TokenResponse, UserResponse
from app.security import DUMMY_HASH, issue_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse,
             responses={401: {"description": "Invalid credentials"}})
def login(credentials: LoginRequest, session: DatabaseSession, response: Response) -> TokenResponse:
    user = find_user_by_username(session, credentials.username)
    candidate = credentials.password.get_secret_value()
    valid = verify_password(candidate, user.hashed_password if user else DUMMY_HASH)
    if user is None or not user.is_active or not valid:
        raise auth_required()
    response.headers["Cache-Control"] = "no-store"
    return TokenResponse(access_token=issue_access_token(user.id))


@router.get("/me", response_model=UserResponse,
            responses={401: {"description": "Invalid credentials or session"}})
def me(user: CurrentUser, response: Response) -> UserResponse:
    response.headers["Cache-Control"] = "no-store"
    return UserResponse(
        username=user.username, role=user.role, is_active=user.is_active,
        created_at=user.created_at.replace(tzinfo=UTC),
    )
