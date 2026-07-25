import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import math
from typing import List, Dict, Any

def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great-circle distance between two points on the Earth in kilometers."""
    if any(x is None for x in [lat1, lon1, lat2, lon2]):
        return 0.0
    
    R = 6371.0  # Earth radius in kilometers
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0)**2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c

class BehavioralFeatureExtractor:
    """
    Transforms raw access logs into rolling sliding-window behavioral feature vectors per entity.
    Calculates geo-velocity, failed auth ratios, off-hours ratios, resource entropy, and device mismatch scores.
    """

    FEATURE_NAMES = [
        "failed_auth_ratio",
        "geo_velocity_kmh",
        "unique_resources_count",
        "off_hours_ratio",
        "device_mismatch_score",
        "command_entropy",
        "avg_session_duration",
        "login_burst_rate"
    ]

    def extract_features(self, events_df: pd.DataFrame, window_hours: int = 24) -> pd.DataFrame:
        if events_df.empty:
            return pd.DataFrame(columns=["entity_id"] + self.FEATURE_NAMES)

        df = events_df.copy()
        if not pd.api.types.is_datetime64_any_dtype(df["timestamp"]):
            df["timestamp"] = pd.to_datetime(df["timestamp"])

        df = df.sort_values(["entity_id", "timestamp"]).reset_index(drop=True)

        features_list = []

        # Process per entity
        for entity_id, group in df.groupby("entity_id"):
            group = group.reset_index(drop=True)
            
            # Baseline device fingerprint (most frequent OS/MAC)
            baseline_os = None
            baseline_mac = None
            if not group.empty and "device_fingerprint" in group.columns:
                fingerprints = group["device_fingerprint"].tolist()
                os_counts = {}
                mac_counts = {}
                for fp in fingerprints:
                    if isinstance(fp, dict):
                        os_counts[fp.get("os")] = os_counts.get(fp.get("os"), 0) + 1
                        mac_counts[fp.get("mac")] = mac_counts.get(fp.get("mac"), 0) + 1
                if os_counts:
                    baseline_os = max(os_counts, key=os_counts.get)
                if mac_counts:
                    baseline_mac = max(mac_counts, key=mac_counts.get)

            # Compute features for each event window ending at event timestamp
            for i in range(len(group)):
                current_event = group.iloc[i]
                current_ts = current_event["timestamp"]
                window_start = current_ts - timedelta(hours=window_hours)

                # Filter window events
                window_df = group[(group["timestamp"] >= window_start) & (group["timestamp"] <= current_ts)]
                window_size = len(window_df)

                # 1. Failed Auth Ratio
                failed_count = (window_df["status"] == "FAILURE").sum()
                failed_auth_ratio = failed_count / max(1, window_size)

                # 2. Geo-Velocity (km/h) from previous event
                geo_velocity = 0.0
                if i > 0:
                    prev_event = group.iloc[i - 1]
                    time_delta_hours = (current_ts - prev_event["timestamp"]).total_seconds() / 3600.0
                    if time_delta_hours > 0.001:  # avoid division by zero
                        dist_km = haversine_distance_km(
                            prev_event.get("geo_lat"), prev_event.get("geo_lon"),
                            current_event.get("geo_lat"), current_event.get("geo_lon")
                        )
                        geo_velocity = dist_km / time_delta_hours

                # 3. Unique Resources Count
                unique_resources = window_df["resource_accessed"].nunique()

                # 4. Off-Hours Ratio (Outside 08:00 - 18:00)
                hours = window_df["timestamp"].dt.hour
                off_hours_count = ((hours < 8) | (hours > 18)).sum()
                off_hours_ratio = off_hours_count / max(1, window_size)

                # 5. Device Mismatch Score
                curr_fp = current_event.get("device_fingerprint", {})
                mismatch_score = 0.0
                if isinstance(curr_fp, dict):
                    if baseline_os and curr_fp.get("os") != baseline_os:
                        mismatch_score += 0.5
                    if baseline_mac and curr_fp.get("mac") != baseline_mac:
                        mismatch_score += 0.5

                # 6. Command Entropy / Suspicious Command Score
                suspicious_keywords = ["sudo", "shadow", "nc", "dump", "chmod", "scp"]
                command_score = 0.0
                for cmds in window_df["command_sequence"]:
                    if isinstance(cmds, list):
                        for cmd in cmds:
                            if any(kw in cmd for kw in suspicious_keywords):
                                command_score += 1.0
                command_entropy = min(1.0, command_score / max(1, window_size))

                # 7. Average Session Duration
                avg_duration = window_df["session_duration"].mean() if "session_duration" in window_df.columns else 0.0

                # 8. Login Burst Rate (events / min in window)
                window_duration_mins = max(1.0, (current_ts - window_start).total_seconds() / 60.0)
                burst_rate = window_size / window_duration_mins

                features_list.append({
                    "log_id": current_event.get("log_id"),
                    "entity_id": entity_id,
                    "timestamp": current_ts,
                    "failed_auth_ratio": float(failed_auth_ratio),
                    "geo_velocity_kmh": float(geo_velocity),
                    "unique_resources_count": int(unique_resources),
                    "off_hours_ratio": float(off_hours_ratio),
                    "device_mismatch_score": float(mismatch_score),
                    "command_entropy": float(command_entropy),
                    "avg_session_duration": float(avg_duration),
                    "login_burst_rate": float(burst_rate)
                })

        return pd.DataFrame(features_list)
