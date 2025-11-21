from pydantic import BaseModel, ConfigDict
from typing import Optional

class SourceBase(BaseModel):
    name: str
    source_type: str
    url: Optional[str] = None

class SourceCreate(SourceBase):
    pass

class SourceUpdate(BaseModel):
    name: Optional[str] = None
    source_type: Optional[str] = None
    url: Optional[str] = None

class SourceResponse(SourceBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
