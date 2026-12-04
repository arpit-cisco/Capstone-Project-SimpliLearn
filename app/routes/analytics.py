from fastapi import APIRouter, Depends

from app.auth import get_current_user
from app.db.database import DatabaseSession
from app.models import DeviceAnalytics
from app.repositories.sqlite_analytics import read_analytics

router = APIRouter(
    tags=["analytics"], dependencies=[Depends(get_current_user)],
    responses={401: {"description": "Authentication required"}},
)


@router.get("/analytics/devices", response_model=DeviceAnalytics)
def device_analytics(session: DatabaseSession) -> DeviceAnalytics:
    return read_analytics(session)
