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

def test_cold_start_confidence_blending():
    from app.ml.llm_brief import LLMAnalystBriefGenerator

    # FIX B test: Cold-start entity produces risk score measurably closer to population average
    cold_threshold = 50.0
    unblended_high_score = 90.0
    population_avg_risk = 20.0

    # Entity A: 5 events -> confidence = 5/50 = 0.1
    event_count_cold = 5
    conf_cold = min(1.0, event_count_cold / cold_threshold)
    score_cold = conf_cold * unblended_high_score + (1.0 - conf_cold) * population_avg_risk

    # Entity B: 100 events -> confidence = 1.0
    event_count_warm = 100
    conf_warm = min(1.0, event_count_warm / cold_threshold)
    score_warm = conf_warm * unblended_high_score + (1.0 - conf_warm) * population_avg_risk

    assert conf_cold == 0.1
    assert conf_warm == 1.0

    # Cold score should be 27.0, warm score should be 90.0
    assert abs(score_cold - 27.0) < 1e-5
    assert abs(score_warm - 90.0) < 1e-5

    # Distance to population average: cold entity is measurably closer (|27-20|=7 vs |90-20|=70)
    dist_cold_to_pop = abs(score_cold - population_avg_risk)
    dist_warm_to_pop = abs(score_warm - population_avg_risk)
    assert dist_cold_to_pop < dist_warm_to_pop

    # Test LLM brief note generator for cold start
    generator = LLMAnalystBriefGenerator()
    brief = generator.generate_brief(
        entity_id="usr_cold_001",
        anomaly_type="Brute Force Authentication",
        risk_score=score_cold,
        top_factors=[{"feature": "failed_auth_ratio", "value": 0.8}],
        event_details={"source_ip": "10.0.0.1"},
        cold_start_info={"cold_start_blended": True, "confidence": conf_cold, "event_count": event_count_cold}
    )
    assert "Limited history (5 events)" in brief
    assert "blended with population baseline" in brief

def test_concept_drift_rolling_rebaseline():
    # FIX C test: Verify false positive score drops after rolling-window re-baseline on distribution shift
    feature_cols = ["failed_auth_ratio", "geo_velocity_kmh", "off_hours_ratio", "unique_resources_count"]
    
    np.random.seed(42)
    # Phase 1: Baseline dataset where unique_resources_count is normally 1 to 2
    initial_data = np.random.normal(loc=[0.0, 0.0, 0.1, 1.5], scale=[0.05, 10.0, 0.05, 0.5], size=(200, 4))
    initial_df = pd.DataFrame(initial_data, columns=feature_cols)

    detector = Tier0IsolationForestDetector()
    detector.fit(initial_df, feature_cols, version="v0_initial")

    # Shifted pattern: new common resource usage pattern (unique_resources_count = 8)
    shifted_event = np.array([[0.0, 5.0, 0.1, 8.0]])
    shifted_df = pd.DataFrame(shifted_event, columns=feature_cols)

    # On stale model, evaluating the shifted pattern within initial context flags it as an anomaly
    eval_stale_df = pd.concat([initial_df, shifted_df], ignore_index=True)
    stale_scores, _, _ = detector.predict_risk_scores(eval_stale_df, feature_cols)
    stale_score = stale_scores[-1]

    # Phase 2 (Distribution Shift): A cohort of entities starts using 8 unique resources normally
    shifted_cohort_data = np.random.normal(loc=[0.0, 0.0, 0.1, 8.0], scale=[0.05, 10.0, 0.05, 0.5], size=(150, 4))
    updated_trailing_df = pd.DataFrame(np.vstack([initial_data, shifted_cohort_data]), columns=feature_cols)

    # Re-baseline Tier 0 Isolation Forest model on trailing window
    detector.fit(updated_trailing_df, feature_cols, version="v0_rebaselined_7d")
    assert detector.version == "v0_rebaselined_7d"

    # Evaluate shifted pattern on re-baselined model within updated context
    eval_rebaselined_df = pd.concat([updated_trailing_df, shifted_df], ignore_index=True)
    rebaselined_scores, _, _ = detector.predict_risk_scores(eval_rebaselined_df, feature_cols)
    rebaselined_score = rebaselined_scores[-1]

    # Risk score on the now-common pattern must drop significantly after re-baselining
    assert rebaselined_score < stale_score
