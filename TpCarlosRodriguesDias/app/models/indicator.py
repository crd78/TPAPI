from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class Indicator(Base):
    __tablename__ = "indicators"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, nullable=False, index=True)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    zone_id = Column(Integer, ForeignKey("zones.id"), nullable=True)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=True)
    meta_data = Column(JSON, nullable=True)
    
    # Relations
    zone = relationship("Zone", back_populates="indicators")
    source = relationship("Source", back_populates="indicators")
