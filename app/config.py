from datetime import timedelta
from os import getenv
from pathlib import Path
from secrets import token_urlsafe

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DEFAULT_PAGE_SIZE = 25
DATABASE_URL = getenv("NETPULSE_DATABASE_URL", "sqlite:///./netpulse.db")
JWT_ALGORITHM = "HS256"
JWT_TTL = timedelta(minutes=30)
JWT_ISSUER = "netpulse"
JWT_SECRET_KEY = getenv("JWT_SECRET_KEY") or token_urlsafe(48)
if len(JWT_SECRET_KEY.encode()) < 32:
    raise ValueError("JWT_SECRET_KEY must be at least 32 bytes.")

CORS_ORIGINS = tuple(
    origin.strip()
    for origin in getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if origin.strip()
)
if "*" in CORS_ORIGINS:
    raise ValueError("CORS_ORIGINS must list exact frontend origins.")
