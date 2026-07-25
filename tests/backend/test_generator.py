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
