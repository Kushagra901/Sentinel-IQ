from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
import uuid

class FeedbackCreate(BaseModel):
    analyst_id: str
    action: str = Field(..., description="ACCEPT_TRUE_POSITIVE or REJECT_FALSE_POSITIVE")
    notes: Optional[str] = None

class FeedbackRead(BaseModel):
    feedback_id: uuid.UUID
    alert_id: uuid.UUID
    analyst_id: str
    action: str
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
