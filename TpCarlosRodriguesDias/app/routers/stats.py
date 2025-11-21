from typing import Optional, Dict, Any
from datetime import datetime, timedelta  # ← Ajoutez timedelta ici
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.dependencies.deps import get_db, get_current_user
from app.services.indicator_service import get_indicator_stats
from app.models.indicator import Indicator

router = APIRouter()

@router.get("/overview")
def get_overview_stats(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get overview statistics for all indicator types"""
    
    # Récupérer tous les types d'indicateurs
    indicator_types = db.query(Indicator.type).distinct().all()
    
    stats = {}
    for (indicator_type,) in indicator_types:
        stats[indicator_type] = get_indicator_stats(db, indicator_type)
    
    # Statistiques globales
    total_stats = get_indicator_stats(db)
    
    return {
        "total": total_stats,
        "by_type": stats
    }

@router.get("/trends")
def get_trends(
    indicator_type: str = Query(...),
    days: int = Query(7, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get trends for a specific indicator type over time"""
    
    from_date = datetime.utcnow() - timedelta(days=days)
    
    # Grouper par jour
    results = db.query(
        func.date(Indicator.timestamp).label('date'),
        func.avg(Indicator.value).label('avg_value'),
        func.min(Indicator.value).label('min_value'),
        func.max(Indicator.value).label('max_value'),
        func.count(Indicator.id).label('count')
    ).filter(
        Indicator.type == indicator_type,
        Indicator.timestamp >= from_date
    ).group_by(
        func.date(Indicator.timestamp)
    ).order_by(
        func.date(Indicator.timestamp)
    ).all()
    
    return {
        "indicator_type": indicator_type,
        "period_days": days,
        "data": [
            {
                "date": str(r.date),
                "average": float(r.avg_value) if r.avg_value else 0,
                "min": float(r.min_value) if r.min_value else 0,
                "max": float(r.max_value) if r.max_value else 0,
                "count": r.count
            }
            for r in results
        ]
    }

@router.get("/comparison")
def get_comparison_stats(
    indicator_types: str = Query(..., description="Comma-separated list of indicator types"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Compare statistics across multiple indicator types"""
    
    types_list = [t.strip() for t in indicator_types.split(',')]
    
    comparison = {}
    for indicator_type in types_list:
        comparison[indicator_type] = get_indicator_stats(db, indicator_type)
    
    return {
        "types": types_list,
        "comparison": comparison
    }
