from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import uuid

class FactorAttribution(BaseModel):
    feature: str
    attribution: float
    value: Any

class AlertBase(BaseModel):
    entity_id: str
    timestamp: datetime
    risk_score: float = Field(..., ge=0.0, le=100.0)
    anomaly_type: str
    tier0_score: float
    tier1_score: Optional[float] = None
    confidence_score: Optional[float] = 1.0
    cold_start_blended: Optional[bool] = False
    primary_factors: List[FactorAttribution]
    llm_brief: str
    status: str = "OPEN"

class AlertCreate(AlertBase):
    pass

class AlertRead(AlertBase):
    alert_id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True

class AlertListResponse(BaseModel):
    total: int
    alerts: List[AlertRead]
