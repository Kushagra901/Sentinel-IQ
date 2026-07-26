from typing import Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.detection_service import DetectionService

router = APIRouter()

@router.post("/run", response_model=Dict[str, Any])
def trigger_detection(
    window_hours: int = Query(24, ge=1, le=168, description="Sliding window lookback in hours"),
    tier: int = Query(1, ge=0, le=1, description="0 = Isolation Forest Baseline, 1 = Tier 1 Sequence Ensemble"),
    db: Session = Depends(get_db)
):
    """
    Run the behavioral anomaly detection pipeline over stored access logs.
    Calculates sliding window features, evaluates Isolation Forest & GRU models,
    calibrates risk scores to the 1% alert budget, computes SHAP attributions, and generates LLM briefs.
    """
    service = DetectionService()
    result = service.run_detection_pipeline(db, window_hours=window_hours, use_tier1=(tier == 1))
    return result

@router.post("/rebaseline", response_model=Dict[str, Any])
def trigger_rebaseline(
    drift_window_days: int = Query(None, ge=1, le=90, description="Trailing window in days for model re-baselining"),
    db: Session = Depends(get_db)
):
    """
    Trigger rolling-window retraining of the Tier 0 Isolation Forest model
    on trailing historical access logs to adapt to concept drift.
    Logs re-baseline event metadata to the DB.
    """
    service = DetectionService()
    result = service.rebaseline_tier0(db, drift_window_days=drift_window_days)
    return result
