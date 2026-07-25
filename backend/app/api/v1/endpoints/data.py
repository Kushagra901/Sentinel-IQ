from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import event
from app.services.ingestion_service import IngestionService
from app.ml.generator import SyntheticSecurityDataGenerator

router = APIRouter()

@router.post("/generate", response_model=Dict[str, Any], status_code=status.HTTP_200_OK)
def generate_synthetic_data(req: event.DataGenerationRequest, db: Session = Depends(get_db)):
    """
    Generate synthetic UEBA security access logs matching standard cybersecurity attack specifications.
    Simulates habitual baseline and 7 distinct attack patterns + insider drift edge cases.
    """
    try:
        generator = SyntheticSecurityDataGenerator(num_entities=req.num_entities)
        events_df, labels_df = generator.generate_dataset(
            num_events=req.num_events,
            attack_rate=req.attack_injection_rate
        )

        # Convert events dataframe to Pydantic objects
        logs_to_ingest = []
        for _, row in events_df.iterrows():
            logs_to_ingest.append(event.AccessLogCreate(
                entity_id=row["entity_id"],
                entity_type=row["entity_type"],
                timestamp=row["timestamp"],
                source_ip=row["source_ip"],
                geo_location=row["geo_location"],
                geo_lat=row.get("geo_lat"),
                geo_lon=row.get("geo_lon"),
                resource_accessed=row["resource_accessed"],
                auth_method=row["auth_method"],
                session_duration=int(row["session_duration"]),
                command_sequence=row.get("command_sequence", []),
                device_fingerprint=row.get("device_fingerprint", {}),
                status=row.get("status", "SUCCESS")
            ))

        service = IngestionService()
        result = service.ingest_events(db, logs_to_ingest)

        breakdown = labels_df["anomaly_category"].value_counts().to_dict()

        return {
            "status": "success",
            "events_generated": result["ingested"],
            "entities_created": req.num_entities,
            "attack_breakdown": breakdown
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate synthetic data: {str(e)}")

@router.post("/ingest", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def ingest_access_events(events: List[event.AccessLogCreate], db: Session = Depends(get_db)):
    """
    Ingest a batch of raw access logs into the database and update entity profiles.
    """
    service = IngestionService()
    result = service.ingest_events(db, events)
    return result
