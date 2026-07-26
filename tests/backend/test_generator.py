import pytest
from app.ml.generator import SyntheticSecurityDataGenerator

def test_synthetic_data_generation():
    generator = SyntheticSecurityDataGenerator(num_entities=20)
    events_df, labels_df = generator.generate_dataset(num_events=200, attack_rate=0.05)

    assert not events_df.empty
    assert len(events_df) == len(labels_df)
    assert "entity_id" in events_df.columns
    assert "ground_truth_label" in labels_df.columns
    assert set(labels_df["ground_truth_label"].unique()).issubset({"normal", "anomaly"})

def test_auto_seed_demo_data_idempotency():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.database import Base
    from app.ml.seed_and_detect import seed_demo_data_if_empty
    from app.db import models

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine)
    db = TestingSession()

    # First run on empty DB: should seed data and run detection
    res1 = seed_demo_data_if_empty(db, num_entities=10, num_events=100, attack_rate=0.05)
    assert res1["status"] == "success"
    ingested_count = int(res1["events_ingested"])
    assert ingested_count > 0
    assert db.query(models.AccessLog).count() == ingested_count

    # Second run on non-empty DB: should skip auto-seed (idempotent)
    res2 = seed_demo_data_if_empty(db, num_entities=10, num_events=100, attack_rate=0.05)
    assert res2["status"] == "skipped"
    assert res2["reason"] == "data_exists"
    assert db.query(models.AccessLog).count() == ingested_count
