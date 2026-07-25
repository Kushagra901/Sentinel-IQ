import pandas as pd
from typing import Dict, Any

class RuleInformedAnomalyClassifier:
    """
    Classifies raw anomaly scores into specific cybersecurity attack categories
    based on dominant feature signatures extracted from sliding-window metrics.
    """

    CATEGORIES = [
        "Brute Force Authentication",
        "Impossible Travel & Geo-Velocity",
        "Credential Stuffing Campaign",
        "Lateral Movement & Privilege Abuse",
        "Device Fingerprint Spoofing",
        "Low-and-Slow Data Exfiltration",
        "Insider Drift / Baseline Deviation",
        "Unclassified Anomaly"
    ]

    def classify_anomaly(self, feature_row: Dict[str, Any]) -> str:
        failed_auth_ratio = feature_row.get("failed_auth_ratio", 0.0)
        geo_velocity = feature_row.get("geo_velocity_kmh", 0.0)
        unique_resources = feature_row.get("unique_resources_count", 0)
        off_hours_ratio = feature_row.get("off_hours_ratio", 0.0)
        device_mismatch = feature_row.get("device_mismatch_score", 0.0)
        command_entropy = feature_row.get("command_entropy", 0.0)
        burst_rate = feature_row.get("login_burst_rate", 0.0)

        # 1. Impossible Travel Rule
        if geo_velocity > 500.0:
            return "Impossible Travel & Geo-Velocity"

        # 2. Brute Force Rule
        if failed_auth_ratio >= 0.5 and burst_rate >= 0.2:
            return "Brute Force Authentication"

        # 3. Credential Stuffing Rule
        if failed_auth_ratio >= 0.6:
            return "Credential Stuffing Campaign"

        # 4. Device Spoofing Rule
        if device_mismatch >= 0.5:
            return "Device Fingerprint Spoofing"

        # 5. Lateral Movement & Privileged Escalation Rule
        if command_entropy > 0.4 or (unique_resources >= 4 and off_hours_ratio > 0.3):
            return "Lateral Movement & Privilege Abuse"

        # 6. Low and Slow Exfiltration Rule
        if off_hours_ratio >= 0.7 and unique_resources >= 2:
            return "Low-and-Slow Data Exfiltration"

        # 7. Insider Drift
        if off_hours_ratio >= 0.4 or unique_resources >= 3:
            return "Insider Drift / Baseline Deviation"

        return "Unclassified Anomaly"
