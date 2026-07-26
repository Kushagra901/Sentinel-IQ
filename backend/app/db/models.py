import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, ForeignKey, Text, Index, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base

class Entity(Base):
    __tablename__ = "entities"

    entity_id = Column(String(64), primary_key=True)
    entity_type = Column(String(32), nullable=False) # user, service_account, edge_device
    department = Column(String(64), nullable=True)
    risk_baseline = Column(Float, default=10.0)
    is_cold_start = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)

    access_logs = relationship("AccessLog", back_populates="entity", cascade="all, delete-orphan")
    features = relationship("BehavioralFeature", back_populates="entity", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="entity", cascade="all, delete-orphan")


class AccessLog(Base):
    __tablename__ = "access_logs"

    log_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_id = Column(String(64), ForeignKey("entities.entity_id", ondelete="CASCADE"), nullable=False)
    entity_type = Column(String(32), nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    source_ip = Column(String(45), nullable=False)
    geo_location = Column(String(64), nullable=False)
    geo_lat = Column(Float, nullable=True)
    geo_lon = Column(Float, nullable=True)
    resource_accessed = Column(String(128), nullable=False)
    auth_method = Column(String(32), nullable=False)
    session_duration = Column(Integer, nullable=False) # seconds
    command_sequence = Column(JSONB().with_variant(JSON, "sqlite"), default=list) # JSON array of command strings
    device_fingerprint = Column(JSONB().with_variant(JSON, "sqlite"), nullable=False) # JSON object of OS, MAC, browser
    status = Column(String(16), nullable=False) # SUCCESS / FAILURE
    ground_truth_label = Column(String(64), default="normal") # Hidden during online inference

    entity = relationship("Entity", back_populates="access_logs")

    __table_args__ = (
        Index("idx_access_logs_entity_ts", "entity_id", "timestamp"),
    )


class BehavioralFeature(Base):
    __tablename__ = "behavioral_features"

    feature_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_id = Column(String(64), ForeignKey("entities.entity_id", ondelete="CASCADE"), nullable=False)
    window_start = Column(DateTime(timezone=True), nullable=False)
    window_end = Column(DateTime(timezone=True), nullable=False)
    failed_auth_ratio = Column(Float, nullable=False, default=0.0)
    geo_velocity_kmh = Column(Float, nullable=False, default=0.0)
    unique_resources_count = Column(Integer, nullable=False, default=0)
    off_hours_ratio = Column(Float, nullable=False, default=0.0)
    device_mismatch_score = Column(Float, nullable=False, default=0.0)
    command_entropy = Column(Float, nullable=False, default=0.0)
    avg_session_duration = Column(Float, nullable=False, default=0.0)
    login_burst_rate = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    entity = relationship("Entity", back_populates="features")

    __table_args__ = (
        Index("idx_features_entity_window", "entity_id", "window_end"),
    )


class Alert(Base):
    __tablename__ = "alerts"

    alert_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_id = Column(String(64), ForeignKey("entities.entity_id", ondelete="CASCADE"), nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    risk_score = Column(Float, nullable=False, index=True) # 0.0 to 100.0
    anomaly_type = Column(String(64), nullable=False)
    tier0_score = Column(Float, nullable=False)
    tier1_score = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True, default=1.0)
    cold_start_blended = Column(Boolean, nullable=True, default=False)
    primary_factors = Column(JSONB().with_variant(JSON, "sqlite"), nullable=False) # list of {feature, attribution, value}
    llm_brief = Column(Text, nullable=False)
    status = Column(String(32), nullable=False, default="OPEN") # OPEN, INVESTIGATING, ACCEPTED, REJECTED
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    entity = relationship("Entity", back_populates="alerts")
    feedback = relationship("AnalystFeedback", back_populates="alert", cascade="all, delete-orphan")


class AnalystFeedback(Base):
    __tablename__ = "analyst_feedback"

    feedback_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    alert_id = Column(UUID(as_uuid=True), ForeignKey("alerts.alert_id", ondelete="CASCADE"), nullable=False)
    analyst_id = Column(String(64), nullable=False)
    action = Column(String(32), nullable=False) # ACCEPT_TRUE_POSITIVE, REJECT_FALSE_POSITIVE
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    alert = relationship("Alert", back_populates="feedback")


class ModelMetadata(Base):
    __tablename__ = "model_metadata"

    model_id = Column(String(64), primary_key=True)
    model_tier = Column(String(16), nullable=False) # TIER_0, TIER_1, ENSEMBLE
    version = Column(String(32), nullable=False)
    metrics = Column(JSONB().with_variant(JSON, "sqlite"), nullable=False)
    hyperparameters = Column(JSONB().with_variant(JSON, "sqlite"), nullable=False)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
