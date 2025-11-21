from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.dependencies.deps import get_db, get_current_user, get_current_admin_user
from app.services.indicator_service import get_indicators, create_indicator, update_indicator, delete_indicator
from app.schemas.indicator import IndicatorCreate, IndicatorUpdate, IndicatorResponse
import io
import csv

router = APIRouter()

@router.get("/")
def list_indicators(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=10000),  # ⬅️ Augmenté la limite
    type: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get paginated list of indicators with optional filters"""
    result = get_indicators(
        db=db,
        page=page,
        per_page=per_page,
        indicator_type=type,
        from_date=from_date,
        to_date=to_date
    )
    
    return result

@router.get("/export/csv")
def export_indicators_csv(
    type: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user)
):
    """Export all indicators as CSV (admin only)"""
    result = get_indicators(
        db=db,
        page=1,
        per_page=100000,
        indicator_type=type,
        from_date=from_date,
        to_date=to_date
    )
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow(['Type', 'Valeur', 'Unité', 'Source', 'Zone', 'Date', 'Métadonnées'])
    
    for indicator in result['data']:
        writer.writerow([
            indicator.type,
            indicator.value,
            indicator.unit,
            indicator.meta_data.get('source', '') if indicator.meta_data else '',
            indicator.zone_id or '',
            indicator.timestamp.isoformat(),
            str(indicator.meta_data) if indicator.meta_data else ''
        ])
    
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=ecotrack-export-{datetime.now().strftime('%Y%m%d')}.csv"
        }
    )

@router.post("/", response_model=IndicatorResponse)
def create_new_indicator(
    indicator: IndicatorCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create a new indicator"""
    return create_indicator(db=db, indicator=indicator)

@router.put("/{indicator_id}", response_model=IndicatorResponse)
def update_existing_indicator(
    indicator_id: int,
    indicator: IndicatorUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update an existing indicator"""
    updated = update_indicator(db=db, indicator_id=indicator_id, indicator=indicator)
    if not updated:
        raise HTTPException(status_code=404, detail="Indicator not found")
    return updated

@router.delete("/{indicator_id}")
def delete_existing_indicator(
    indicator_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete an indicator"""
    if not delete_indicator(db=db, indicator_id=indicator_id):
        raise HTTPException(status_code=404, detail="Indicator not found")
    return {"message": "Indicator deleted successfully"}