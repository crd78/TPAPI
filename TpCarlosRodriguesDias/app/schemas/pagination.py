from typing import List
from pydantic import BaseModel
from app.schemas.indicator import IndicatorResponse

class Pagination(BaseModel):
    page: int
    per_page: int
    total: int
    total_pages: int

class PaginatedIndicators(BaseModel):
    data: List[IndicatorResponse]
    pagination: Pagination