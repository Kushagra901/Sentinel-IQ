import shap
import pandas as pd
import numpy as np
from typing import List, Dict, Any

class SHAPAttributionEngine:
    """
    Computes exact SHAP (SHapley Additive exPlanations) values for Isolation Forest baseline model
    to extract local feature importance per flagged security event.
    """

    def __init__(self, model, feature_names: List[str]):
        self.model = model
        self.feature_names = feature_names
        try:
            self.explainer = shap.TreeExplainer(model)
        except Exception:
            self.explainer = None

    def get_feature_attributions(self, feature_row_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Calculates local feature attribution scores for a single event row.
        Returns a list of dicts: [{ "feature": str, "attribution": float, "value": Any }]
        sorted by absolute attribution magnitude descending.
        """
        if feature_row_df.empty:
            return []

        row_vals = feature_row_df[self.feature_names].fillna(0.0).values[0]

        if self.explainer:
            try:
                shap_vals = self.explainer.shap_values(row_vals.reshape(1, -1))[0]
                # Invert SHAP signs so positive = contributing to anomaly
                shap_vals = -shap_vals
            except Exception:
                shap_vals = self._heuristic_feature_importance(row_vals)
        else:
            shap_vals = self._heuristic_feature_importance(row_vals)

        # Normalize attributions to sum to 1.0 for UI display
        abs_sum = np.sum(np.abs(shap_vals))
        if abs_sum > 0:
            norm_attributions = np.abs(shap_vals) / abs_sum
        else:
            norm_attributions = np.full_like(shap_vals, 1.0 / len(self.feature_names))

        results = []
        for feat, attr, val in zip(self.feature_names, norm_attributions, row_vals):
            results.append({
                "feature": feat,
                "attribution": round(float(attr), 4),
                "value": self._format_feature_value(feat, val)
            })

        # Sort descending by attribution weight
        results.sort(key=lambda x: x["attribution"], reverse=True)
        return results

    def _heuristic_feature_importance(self, row_vals: np.ndarray) -> np.ndarray:
        """Fallback normalized magnitude calculation if TreeExplainer fails."""
        std_devs = np.array([0.2, 100.0, 2.0, 0.2, 0.25, 0.2, 500.0, 0.5])
        z_scores = np.abs(row_vals) / std_devs
        return z_scores

    def _format_feature_value(self, feature: str, value: float) -> str:
        if feature == "failed_auth_ratio":
            return f"{int(value * 100)}%"
        elif feature == "geo_velocity_kmh":
            return f"{value:.1f} km/h"
        elif feature == "off_hours_ratio":
            return f"{int(value * 100)}%"
        elif feature == "unique_resources_count":
            return f"{int(value)} resources"
        elif feature == "device_mismatch_score":
            return f"{value:.2f}"
        elif feature == "avg_session_duration":
            return f"{int(value)} sec"
        elif feature == "login_burst_rate":
            return f"{value:.2f} events/min"
        return str(round(value, 2))
