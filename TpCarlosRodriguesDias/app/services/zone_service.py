from sqlalchemy.orm import Session
from app.models.zone import Zone
from app.schemas.zone import ZoneCreate, ZoneUpdate

def get_zone(db: Session, zone_id: int):
    return db.query(Zone).filter(Zone.id == zone_id).first()

def get_zones(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Zone).offset(skip).limit(limit).all()

def create_zone(db: Session, zone: ZoneCreate):
    db_zone = Zone(**zone.model_dump())
    db.add(db_zone)
    db.commit()
    db.refresh(db_zone)
    return db_zone

def update_zone(db: Session, zone_id: int, zone_update: ZoneUpdate):
    db_zone = get_zone(db, zone_id)
    if not db_zone:
        return None
    
    update_data = zone_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_zone, key, value)
    
    db.commit()
    db.refresh(db_zone)
    return db_zone

def delete_zone(db: Session, zone_id: int):
    db_zone = get_zone(db, zone_id)
    if not db_zone:
        return False
    db.delete(db_zone)
    db.commit()
    return True
