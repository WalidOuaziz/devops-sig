from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class POICreate(BaseModel):
    name: str
    category: str
    longitude: float
    latitude: float
    description: Optional[str] = None


class POIResponse(BaseModel):
    id: int
    name: str
    category: str
    longitude: float
    latitude: float
    description: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class POISearchParams(BaseModel):
    category: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    radius_km: Optional[float] = 10.0
    limit: int = 100
