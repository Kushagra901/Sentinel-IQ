from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class EntityBase(BaseModel):
    entity_id: str
    entity_type: str
    department: Optional[str] = None
    risk_baseline: float = 10.0
    is_cold_start: bool = True

class EntityCreate(EntityBase):
    pass

class EntityRead(EntityBase):
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
