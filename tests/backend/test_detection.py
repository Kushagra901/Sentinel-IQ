import pytest
import numpy as np
import pandas as pd
from app.ml.baseline_model import Tier0IsolationForestDetector
from app.ml.classifier import RuleInformedAnomalyClassifier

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
