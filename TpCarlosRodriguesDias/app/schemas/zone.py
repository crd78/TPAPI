from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from app.core.database import Base
from pydantic import BaseModel, ConfigDict
from typing import Optional

class ZoneBase(BaseModel):
    name: str
    zone_type: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class ZoneCreate(ZoneBase):
    pass

class ZoneUpdate(BaseModel):
    name: Optional[str] = None
    zone_type: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class ZoneResponse(ZoneBase):
    id: int

    class Config:
        from_attributes = True

