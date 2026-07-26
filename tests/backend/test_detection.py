import os
import pytest
import numpy as np
import pandas as pd
from app.ml.baseline_model import Tier0IsolationForestDetector
from app.ml.classifier import RuleInformedAnomalyClassifier
from app.ml.generator import SyntheticSecurityDataGenerator
from app.ml.sequence_model import Tier1SequenceDetector, train_gru_model

def test_tier0_isolation_forest():
    detector = Tier0IsolationForestDetector()
    feature_cols = ["failed_auth_ratio", "geo_velocity_kmh", "off_hours_ratio"]

    np.random.seed(42)
    normal_data = np.random.normal(loc=0.0, scale=1.0, size=(100, 3))
    anomaly_data = np.array([[0.9, 5000.0, 0.8], [0.8, 4000.0, 0.9]])

    data = np.vstack([normal_data, anomaly_data])
    df = pd.DataFrame(data, columns=feature_cols)

    detector.fit(df, feature_cols)
    scores, is_anomaly, cutoff = detector.predict_risk_scores(df, feature_cols, target_budget_pct=2.0)

    assert len(scores) == 102
    assert scores.max() <= 100.0
    assert scores.min() >= 0.0
    # Top anomalies should have high risk score
    assert scores[-1] > cutoff

def test_anomaly_classifier():
    classifier = RuleInformedAnomalyClassifier()

    cat_impossible = classifier.classify_anomaly({"geo_velocity_kmh": 1200.0})
    assert cat_impossible == "Impossible Travel & Geo-Velocity"

    cat_brute = classifier.classify_anomaly({"failed_auth_ratio": 0.8, "login_burst_rate": 0.5})
    assert cat_brute == "Brute Force Authentication"

    cat_device = classifier.classify_anomaly({"device_mismatch_score": 0.8})
    assert cat_device == "Device Fingerprint Spoofing"

def test_gru_training_and_evaluation(tmp_path):
    # FIX A acceptance test: GRU validation PR-AUC must be meaningfully above random baseline (>0.3)
    generator = SyntheticSecurityDataGenerator(num_entities=30)
    events_df, labels_df = generator.generate_dataset(num_events=1000, attack_rate=0.05)

    temp_artifact = str(tmp_path / "test_gru_weights.pt")

    metrics = train_gru_model(
        events_df=events_df,
        labels_df=labels_df,
        artifact_path=temp_artifact,
        epochs=15,
        patience=5,
        lr=0.005
    )

    assert metrics["status"] == "success"
    assert os.path.exists(temp_artifact)
    # Validation PR-AUC acceptance criterion: > 0.3
    assert metrics["val_pr_auc"] > 0.30

    # Test model reloading and inference
    detector = Tier1SequenceDetector(artifact_path=temp_artifact)
    assert detector.is_trained is True

    seq_scores = detector.predict_sequence_scores(events_df)
    assert len(seq_scores) == len(events_df)
    assert seq_scores.max() <= 100.0
    assert seq_scores.min() >= 0.0

    # Test configurable ensemble blending
    t0_scores = np.full(len(events_df), 50.0)
    blended_50_50 = detector.blend_ensemble(t0_scores, seq_scores, weight_tier0=0.50)
    np.testing.assert_allclose(blended_50_50, 0.50 * t0_scores + 0.50 * seq_scores)
