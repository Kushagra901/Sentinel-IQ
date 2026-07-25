from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import uuid

class AccessLogBase(BaseModel):
    entity_id: str
    entity_type: str = Field(..., description="user / service_account / edge_device")
    timestamp: datetime
    source_ip: str
    geo_location: str
    geo_lat: Optional[float] = None
    geo_lon: Optional[float] = None
    resource_accessed: str
    auth_method: str
    session_duration: int
    command_sequence: List[str] = Field(default_factory=list)
    device_fingerprint: Dict[str, Any]
    status: str = "SUCCESS"
    ground_truth_label: Optional[str] = "normal"

class AccessLogCreate(AccessLogBase):
    pass

class AccessLogRead(AccessLogBase):
    log_id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True

class DataGenerationRequest(BaseModel):
    num_entities: int = Field(default=100, ge=10, le=1000)
    num_events: int = Field(default=10000, ge=100, le=100000)
    attack_injection_rate: float = Field(default=0.02, ge=0.005, le=0.10)
    seed: int = Field(default=42)
