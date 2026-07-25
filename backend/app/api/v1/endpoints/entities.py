from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.db import crud, models
from app.schemas import entity, event

router = APIRouter()

@router.get("/{entity_id}/history", response_model=Dict[str, Any])
def get_entity_history(entity_id: str, db: Session = Depends(get_db)):
    """
    Retrieve entity baseline profile, complete access log timeline history,
    and past alert occurrences.
    """
    db_entity = crud.get_entity(db, entity_id)
    if not db_entity:
        raise HTTPException(status_code=404, detail="Entity profile not found")

    logs = crud.get_access_logs_by_entity(db, entity_id, limit=100)
    alerts = db.query(models.Alert).filter(models.Alert.entity_id == entity_id).order_by(models.Alert.timestamp.desc()).all()

    logs_formatted = []
    for log in logs:
        logs_formatted.append({
            "log_id": str(log.log_id),
            "timestamp": log.timestamp.isoformat(),
            "source_ip": log.source_ip,
            "geo_location": log.geo_location,
            "resource_accessed": log.resource_accessed,
            "auth_method": log.auth_method,
            "session_duration": log.session_duration,
            "command_sequence": log.command_sequence,
            "status": log.status
        })

    alerts_formatted = []
    for a in alerts:
        alerts_formatted.append({
            "alert_id": str(a.alert_id),
            "timestamp": a.timestamp.isoformat(),
            "risk_score": a.risk_score,
            "anomaly_type": a.anomaly_type,
            "status": a.status
        })

    return {
        "entity": {
            "entity_id": db_entity.entity_id,
            "entity_type": db_entity.entity_type,
            "department": db_entity.department,
            "risk_baseline": db_entity.risk_baseline,
            "is_cold_start": db_entity.is_cold_start
        },
        "logs_count": len(logs_formatted),
        "access_timeline": logs_formatted,
        "past_alerts": alerts_formatted
    }
