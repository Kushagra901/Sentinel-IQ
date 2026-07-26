from sqlalchemy.orm import Session
from app.db import models
from app.schemas import event
from app.services.ingestion_service import IngestionService
from app.services.detection_service import DetectionService
from app.ml.generator import SyntheticSecurityDataGenerator

def seed_demo_data_if_empty(db: Session, num_entities: int = 100, num_events: int = 5000, attack_rate: float = 0.03, force: bool = False):
    """
    Idempotently seed default synthetic UEBA access logs and execute the dual-tier
    anomaly detection pipeline so the system displays live ranked alerts upon boot.
    """
    existing_logs_count = db.query(models.AccessLog).count()
    if existing_logs_count > 0 and not force:
        print(f"[Seed & Detect] Database already contains {existing_logs_count} access logs. Skipping auto-seed.")
        return {
            "status": "skipped",
            "reason": "data_exists",
            "existing_logs": existing_logs_count
        }

    print(f"[Seed & Detect] Generating synthetic dataset ({num_entities} entities, {num_events} events)...")
    generator = SyntheticSecurityDataGenerator(num_entities=num_entities)
    events_df, labels_df = generator.generate_dataset(num_events=num_events, attack_rate=attack_rate)
    if "ground_truth_label" not in events_df.columns and not labels_df.empty:
        events_df = events_df.merge(labels_df[["log_id", "ground_truth_label"]], on="log_id", how="left")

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
            status=row.get("status", "SUCCESS"),
            ground_truth_label=row.get("ground_truth_label", "normal")
        ))

    ingestion_service = IngestionService()
    ingest_res = ingestion_service.ingest_events(db, logs_to_ingest)
    print(f"[Seed & Detect] Ingested {ingest_res.get('ingested', 0)} events into database.")

    print("[Seed & Detect] Executing dual-tier anomaly detection pipeline...")
    detection_service = DetectionService()
    detect_res = detection_service.run_detection_pipeline(db, window_hours=24, use_tier1=True)
    print(f"[Seed & Detect] Detection complete: {detect_res.get('alerts_flagged', 0)} alerts flagged.")

    return {
        "status": "success",
        "events_ingested": ingest_res.get("ingested", 0),
        "alerts_flagged": detect_res.get("alerts_flagged", 0)
    }

if __name__ == "__main__":
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        seed_demo_data_if_empty(db, force=True)
    finally:
        db.close()
