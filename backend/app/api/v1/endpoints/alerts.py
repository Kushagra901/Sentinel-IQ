from typing import Optional, List
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import alert, feedback
from app.db import crud
from app.services.feedback_service import FeedbackService

router = APIRouter()

@router.get("", response_model=alert.AlertListResponse)
def get_alert_queue(
    min_risk: float = Query(0.0, ge=0.0, le=100.0),
    status_filter: Optional[str] = Query(None, alias="status"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Retrieve ranked SOC alert queue ordered by risk score descending.
    Supports filtering by minimum risk score threshold and alert resolution status.
    """
    alerts_list = crud.get_alerts(db, min_risk=min_risk, status=status_filter, limit=limit, offset=offset)
    total_count = crud.count_alerts(db, min_risk=min_risk, status=status_filter)
    return {"total": total_count, "alerts": alerts_list}

@router.get("/{alert_id}", response_model=alert.AlertRead)
def get_alert_detail(alert_id: uuid.UUID, db: Session = Depends(get_db)):
    """
    Retrieve single alert object including SHAP factor attributions and natural-language brief.
    """
    db_alert = crud.get_alert_by_id(db, alert_id)
    if not db_alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return db_alert

@router.post("/{alert_id}/feedback", status_code=status.HTTP_200_OK)
def submit_analyst_feedback(
    alert_id: uuid.UUID,
    fb: feedback.FeedbackCreate,
    db: Session = Depends(get_db)
):
    """
    Submit analyst verdict (ACCEPT_TRUE_POSITIVE or REJECT_FALSE_POSITIVE).
    Updates alert status and records analyst notes in feedback table.
    """
    db_alert = crud.get_alert_by_id(db, alert_id)
    if not db_alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    service = FeedbackService()
    res = service.submit_feedback(db, alert_id, fb)
    return {"status": "recorded", "alert_id": alert_id, "action": res.action, "new_alert_status": db_alert.status}
