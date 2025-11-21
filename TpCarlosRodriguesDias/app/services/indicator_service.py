from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.indicator import Indicator
from app.schemas.indicator import IndicatorCreate, IndicatorUpdate
from typing import Optional
from datetime import datetime

def get_indicators(
    db: Session,
    page: int = 1,
    per_page: int = 20,
    indicator_type: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None
):
    """Get paginated list of indicators with filters"""
    query = db.query(Indicator)
    
    # Filtres
    if indicator_type:
        query = query.filter(Indicator.type == indicator_type)
    if from_date:
        query = query.filter(Indicator.timestamp >= from_date)
    if to_date:
        query = query.filter(Indicator.timestamp <= to_date)
    
    # Compte total
    total = query.count()
    
    # Pagination
    offset = (page - 1) * per_page
    data = query.order_by(Indicator.timestamp.desc()).offset(offset).limit(per_page).all()
    
    return {
        "data": data,
        "pagination": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page
        }
    }

def create_indicator(db: Session, indicator: IndicatorCreate):
    """Create a new indicator"""
    db_indicator = Indicator(
        type=indicator.type,
        value=indicator.value,
        unit=indicator.unit,
        timestamp=indicator.timestamp or datetime.utcnow(),
        zone_id=indicator.zone_id,
        source_id=indicator.source_id,
        meta_data=indicator.meta_data
    )
    db.add(db_indicator)
    db.commit()
    db.refresh(db_indicator)
    return db_indicator

def update_indicator(db: Session, indicator_id: int, indicator: IndicatorUpdate):
    """Update an existing indicator"""
    db_indicator = db.query(Indicator).filter(Indicator.id == indicator_id).first()
    if not db_indicator:
        return None
    
    # Mettre à jour uniquement les champs fournis
    update_data = indicator.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_indicator, field, value)
    
    db.commit()
    db.refresh(db_indicator)
    return db_indicator

def delete_indicator(db: Session, indicator_id: int):
    """Delete an indicator"""
    db_indicator = db.query(Indicator).filter(Indicator.id == indicator_id).first()
    if not db_indicator:
        return False
    
    db.delete(db_indicator)
    db.commit()
    return True

def get_indicator_stats(db: Session, indicator_type: Optional[str] = None):
    """Get statistics for indicators"""
    query = db.query(
        func.count(Indicator.id).label('count'),
        func.avg(Indicator.value).label('avg'),
        func.min(Indicator.value).label('min'),
        func.max(Indicator.value).label('max')
    )
    
    if indicator_type:
        query = query.filter(Indicator.type == indicator_type)
    
    result = query.first()
    
    return {
        "count": result.count or 0,
        "average": float(result.avg) if result.avg else 0,
        "min": float(result.min) if result.min else 0,
        "max": float(result.max) if result.max else 0
    }