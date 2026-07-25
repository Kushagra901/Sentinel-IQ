from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db import models
from app.schemas import event, alert, feedback, entity
import uuid

def create_entity(db: Session, obj: entity.EntityCreate) -> models.Entity:
    db_entity = models.Entity(**obj.model_dump())
    db.add(db_entity)
    db.commit()
    db.refresh(db_entity)
    return db_entity

def get_entity(db: Session, entity_id: str) -> Optional[models.Entity]:
    return db.query(models.Entity).filter(models.Entity.entity_id == entity_id).first()

def get_or_create_entity(db: Session, entity_id: str, entity_type: str) -> models.Entity:
    db_entity = get_entity(db, entity_id)
    if not db_entity:
        db_entity = models.Entity(
            entity_id=entity_id,
            entity_type=entity_type,
            is_cold_start=True
        )
        db.add(db_entity)
        db.commit()
        db.refresh(db_entity)
    return db_entity

def bulk_insert_access_logs(db: Session, logs: List[event.AccessLogCreate]) -> int:
    log_models = [models.AccessLog(**log.model_dump()) for log in logs]
    db.bulk_save_objects(log_models)
    db.commit()
    return len(log_models)

def get_access_logs_by_entity(db: Session, entity_id: str, limit: int = 100) -> List[models.AccessLog]:
    return db.query(models.AccessLog)\
             .filter(models.AccessLog.entity_id == entity_id)\
             .order_by(desc(models.AccessLog.timestamp))\
             .limit(limit)\
             .all()

def create_alert(db: Session, obj: alert.AlertCreate) -> models.Alert:
    db_alert = models.Alert(**obj.model_dump())
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert

def get_alerts(db: Session, min_risk: float = 0.0, status: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[models.Alert]:
    query = db.query(models.Alert).filter(models.Alert.risk_score >= min_risk)
    if status:
        query = query.filter(models.Alert.status == status)
    return query.order_by(desc(models.Alert.risk_score), desc(models.Alert.timestamp))\
                .offset(offset)\
                .limit(limit)\
                .all()

def get_alert_by_id(db: Session, alert_id: uuid.UUID) -> Optional[models.Alert]:
    return db.query(models.Alert).filter(models.Alert.alert_id == alert_id).first()

def count_alerts(db: Session, min_risk: float = 0.0, status: Optional[str] = None) -> int:
    query = db.query(models.Alert).filter(models.Alert.risk_score >= min_risk)
    if status:
        query = query.filter(models.Alert.status == status)
    return query.count()

def record_feedback(db: Session, alert_id: uuid.UUID, obj: feedback.FeedbackCreate) -> models.AnalystFeedback:
    db_feedback = models.AnalystFeedback(
        alert_id=alert_id,
        analyst_id=obj.analyst_id,
        action=obj.action,
        notes=obj.notes
    )
    db.add(db_feedback)
    
    # Update alert status
    db_alert = get_alert_by_id(db, alert_id)
    if db_alert:
        if obj.action == "ACCEPT_TRUE_POSITIVE":
            db_alert.status = "ACCEPTED"
        elif obj.action == "REJECT_FALSE_POSITIVE":
            db_alert.status = "REJECTED"
            
    db.commit()
    db.refresh(db_feedback)
    return db_feedback
