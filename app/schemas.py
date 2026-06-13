from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    cadastral_number: str = Field(..., min_length=1, examples=["77:01:0001001:1001"])
    latitude: float = Field(..., ge=-90, le=90, examples=[55.7558])
    longitude: float = Field(..., ge=-180, le=180, examples=[37.6173])


class QueryResponse(BaseModel):
    id: int
    cadastral_number: str
    latitude: float
    longitude: float
    result: bool
    created_at: datetime
    completed_at: datetime


class HistoryItem(BaseModel):
    id: int
    cadastral_number: str
    latitude: float
    longitude: float
    request_data: dict[str, Any]
    response_data: dict[str, Any] | None
    result: bool | None
    status: str
    created_at: datetime
    completed_at: datetime | None


class PingResponse(BaseModel):
    status: str = "ok"


class ResultRequest(BaseModel):
    cadastral_number: str
    latitude: float
    longitude: float


class ResultResponse(BaseModel):
    result: bool
