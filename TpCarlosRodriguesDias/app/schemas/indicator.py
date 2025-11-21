from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class IndicatorBase(BaseModel):
    type: str
    value: float
    unit: str
    zone_id: Optional[int] = None
    source_id: Optional[int] = None
    meta_data: Optional[dict] = None

class IndicatorCreate(IndicatorBase):
    timestamp: Optional[datetime] = None

class IndicatorUpdate(BaseModel):
    type: Optional[str] = None
    value: Optional[float] = None
    unit: Optional[str] = None
    timestamp: Optional[datetime] = None
    zone_id: Optional[int] = None
    source_id: Optional[int] = None
    meta_data: Optional[dict] = None

class IndicatorResponse(IndicatorBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True
