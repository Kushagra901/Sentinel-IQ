import pytest
import pandas as pd
from datetime import datetime, timedelta
from app.ml.feature_engineering import BehavioralFeatureExtractor, haversine_distance_km

def test_haversine_distance():
    # Distance between SF (37.7749, -122.4194) and NY (40.7128, -74.0060) ~4129 km
    dist = haversine_distance_km(37.7749, -122.4194, 40.7128, -74.0060)
    assert 4000 < dist < 4300

def test_feature_extraction():
    now = datetime.now()
    events = [
        {
            "log_id": "1",
            "entity_id": "usr_001",
            "timestamp": now - timedelta(minutes=30),
            "source_ip": "1.1.1.1",
            "geo_lat": 37.7749,
            "geo_lon": -122.4194,
            "resource_accessed": "/dashboard",
            "status": "SUCCESS",
            "command_sequence": ["ls"],
            "session_duration": 300,
            "device_fingerprint": {"os": "macOS", "mac": "AA:BB"}
        },
        {
            "log_id": "2",
            "entity_id": "usr_001",
            "timestamp": now,
            "source_ip": "2.2.2.2",
            "geo_lat": 50.1109,
            "geo_lon": 8.6821,
            "resource_accessed": "/admin/config",
            "status": "FAILURE",
            "command_sequence": ["sudo su"],
            "session_duration": 10,
            "device_fingerprint": {"os": "Linux", "mac": "CC:DD"}
        }
    ]
    df_events = pd.DataFrame(events)
    extractor = BehavioralFeatureExtractor()
    df_features = extractor.extract_features(df_events, window_hours=24)

    assert not df_features.empty
    assert len(df_features) == 2
    assert "geo_velocity_kmh" in df_features.columns
    assert df_features.iloc[1]["geo_velocity_kmh"] > 1000.0  # SF to Frankfurt in 30 mins = high velocity
