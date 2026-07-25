from sqlalchemy.orm import Session
import uuid
from app.db import crud
from app.schemas import feedback

class FeedbackService:
    """Handles analyst accept/reject feedback for alert verification and threshold tuning."""

    def submit_feedback(self, db: Session, alert_id: uuid.UUID, obj: feedback.FeedbackCreate):
        return crud.record_feedback(db, alert_id, obj)
