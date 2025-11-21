from sqlalchemy.orm import Session
from app.models.source import Source
from app.schemas.source import SourceCreate, SourceUpdate

def get_source(db: Session, source_id: int):
    return db.query(Source).filter(Source.id == source_id).first()

def get_sources(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Source).offset(skip).limit(limit).all()

def create_source(db: Session, source: SourceCreate):
    db_source = Source(**source.model_dump())
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source

def update_source(db: Session, source_id: int, source_update: SourceUpdate):
    db_source = get_source(db, source_id)
    if not db_source:
        return None
    
    update_data = source_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_source, key, value)
    
    db.commit()
    db.refresh(db_source)
    return db_source

def delete_source(db: Session, source_id: int):
    db_source = get_source(db, source_id)
    if not db_source:
        return False
    db.delete(db_source)
    db.commit()
    return True
