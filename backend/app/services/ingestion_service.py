from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.db import crud
from app.schemas import event

class IngestionService:
    """Handles raw security access log ingestion and entity baseline auto-creation."""

    def ingest_events(self, db: Session, events: List[event.AccessLogCreate]) -> Dict[str, Any]:
        if not events:
            return {"ingested": 0, "status": "empty"}

        # Ensure entities exist in baseline table
        entity_types = {}
        for ev in events:
            entity_types[ev.entity_id] = ev.entity_type

        for eid, etype in entity_types.items():
            crud.get_or_create_entity(db, entity_id=eid, entity_type=etype)

        # Bulk insert access logs
        count = crud.bulk_insert_access_logs(db, events)
        return {"ingested": count, "status": "success"}
