import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import Tuple, Dict, Any, List

class Tier0IsolationForestDetector:
    """
    Tier 0 Baseline Anomaly Detector using Isolation Forest on engineered behavioral features.
    Provides fast, non-parametric anomaly scoring and calibrates raw decision function scores into a 0-100 Risk Score.
    Thresholding is tuned to hit a target analyst alert budget (e.g. top ~1.0% of events).
    """

    def __init__(self, contamination: float = 0.015, random_state: int = 42):
        self.contamination = contamination
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.model = IsolationForest(
            contamination=self.contamination,
            random_state=self.random_state,
            n_estimators=100,
            max_samples="auto"
        )
        self.is_fitted = False
        self.threshold_score = 75.0 # default fallback threshold
        self.last_fitted_at = None
        self.fitted_samples_count = 0
        self.version = "v0_initial"

    def fit(self, features_df: pd.DataFrame, feature_cols: List[str], version: str = None):
        """Fit StandardScaler and Isolation Forest model on baseline features."""
        if features_df.empty or len(features_df) < 10:
            raise ValueError("Insufficient data points to fit Isolation Forest model.")

        from datetime import datetime
        X = features_df[feature_cols].fillna(0.0).values
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled)
        self.is_fitted = True
        self.last_fitted_at = datetime.utcnow()
        self.fitted_samples_count = len(features_df)
        self.version = version or f"v0_rolling_{self.last_fitted_at.strftime('%Y%m%d_%H%M%S')}"
        return self

    def predict_risk_scores(self, features_df: pd.DataFrame, feature_cols: List[str], target_budget_pct: float = 1.0) -> Tuple[np.ndarray, np.ndarray, float]:
        """
        Compute decision function scores and calibrate into a 0-100 normalized risk score array.
        Returns: (risk_scores, is_anomaly_bool_array, threshold_cutoff)
        """
        if not self.is_fitted:
            self.fit(features_df, feature_cols)

        X = features_df[feature_cols].fillna(0.0).values
        X_scaled = self.scaler.transform(X)

        # Isolation Forest decision_function returns negative values for anomalies, positive for normal
        raw_scores = self.model.decision_function(X_scaled)
        
        # Invert raw scores: higher raw score = higher anomaly likelihood
        inv_scores = -raw_scores

        # Min-Max Normalization to [0, 100]
        min_s = inv_scores.min()
        max_s = inv_scores.max()
        if max_s > min_s:
            calibrated_risk = 100.0 * (inv_scores - min_s) / (max_s - min_s)
        else:
            calibrated_risk = np.full_like(inv_scores, 10.0)

        # Apply exponential scaling to stretch high-risk values into 70-100 range
        calibrated_risk = np.power(calibrated_risk / 100.0, 0.7) * 100.0

        # Determine cutoff threshold corresponding to top target_budget_pct (e.g. top 1%)
        percentile_cutoff = 100.0 - target_budget_pct
        threshold_cutoff = float(np.percentile(calibrated_risk, percentile_cutoff))
        
        # Lock minimum threshold at 70.0 for safety
        threshold_cutoff = max(70.0, threshold_cutoff)
        is_anomaly = calibrated_risk >= threshold_cutoff

        return calibrated_risk, is_anomaly, threshold_cutoff

    def get_model_metadata(self) -> Dict[str, Any]:
        return {
            "model_type": "IsolationForest",
            "contamination": self.contamination,
            "n_estimators": 100,
            "is_fitted": self.is_fitted,
            "threshold_score": self.threshold_score
        }
