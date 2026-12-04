from datetime import datetime
from ipaddress import IPv4Address
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.config import DEFAULT_PAGE_SIZE

DeviceType = Literal["router", "switch", "server"]
DeviceStatus = Literal["online", "offline"]


class DeviceRecord(BaseModel):
    device_id: str
    name: str
    device_type: DeviceType
    ip_address: IPv4Address
    status: DeviceStatus = "online"


class DeviceCreate(DeviceRecord):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]

    model_config = ConfigDict(json_schema_extra={"examples": [{
        "device_id": "RTR-101", "name": "Branch Router", "device_type": "router",
        "ip_address": "192.168.10.1", "status": "online",
    }]})


class DeviceResponse(DeviceRecord):
    pass


class StatusUpdate(BaseModel):
    status: DeviceStatus

    model_config = ConfigDict(json_schema_extra={"examples": [{"status": "offline"}]})


class AlertResponse(BaseModel):
    device_id: str
    message: str
    timestamp: datetime


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[DeviceType]


class ProbeResponse(BaseModel):
    device_id: str
    reachable: bool
    simulated: bool


class DeviceQuery(BaseModel):
    status: DeviceStatus | None = None
    device_type: DeviceType | None = None
    search: str | None = None
    limit: int | None = Field(default=None, ge=1, le=100)
    offset: int | None = Field(default=None, ge=0)

    def page_size(self) -> int | None:
        if self.limit is None and self.offset is not None:
            return DEFAULT_PAGE_SIZE
        return self.limit
