from datetime import UTC, datetime
from secrets import token_urlsafe

import jwt
from argon2.exceptions import InvalidHashError, VerificationError
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from app.config import JWT_ALGORITHM, JWT_ISSUER, JWT_SECRET_KEY, JWT_TTL

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash(token_urlsafe(32))


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, encoded: str) -> bool:
    try:
        return password_hash.verify(password, encoded)
    except (UnknownHashError, InvalidHashError, VerificationError, ValueError):
        # Keep a comparable verification cost when a stored hash is malformed.
        password_hash.verify(password, DUMMY_HASH)
        return False


def issue_access_token(user_id: str) -> str:
    now = datetime.now(UTC)
    return jwt.encode(
        {"sub": user_id, "iat": now, "exp": now + JWT_TTL, "iss": JWT_ISSUER},
        JWT_SECRET_KEY, algorithm=JWT_ALGORITHM,
    )


def read_access_token(token: str) -> str | None:
    if len(token) > 4096:
        return None
    try:
        claims = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM], issuer=JWT_ISSUER,
                            options={"require": ["sub", "iat", "exp", "iss"]})
    except jwt.InvalidTokenError:
        return None
    return claims["sub"]
