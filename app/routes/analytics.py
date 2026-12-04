from fastapi import APIRouter

from app.db.database import DatabaseSession
from app.models import DeviceAnalytics
from app.repositories.sqlite_analytics import read_analytics

router = APIRouter(tags=["analytics"])


@router.get("/analytics/devices", response_model=DeviceAnalytics)
def device_analytics(session: DatabaseSession) -> DeviceAnalytics:
    return read_analytics(session)
