import pandas as pd
import numpy as np
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.db import models, crud
from app.schemas import alert
from app.ml.feature_engineering import BehavioralFeatureExtractor
from app.ml.baseline_model import Tier0IsolationForestDetector
from app.ml.sequence_model import Tier1SequenceDetector
from app.ml.classifier import RuleInformedAnomalyClassifier
from app.ml.explainability import SHAPAttributionEngine
from app.ml.llm_brief import LLMAnalystBriefGenerator
from app.config import settings

class DetectionService:
    """
    Core orchestrator for behavioral feature extraction, dual-tier anomaly detection,
    risk score calibration, classification, SHAP attribution, and alert generation.
    """

    def __init__(self):
        self.feature_extractor = BehavioralFeatureExtractor()
        self.tier0_detector = Tier0IsolationForestDetector(contamination=settings.TARGET_CONTAMINATION)
        self.tier1_detector = Tier1SequenceDetector()
        self.classifier = RuleInformedAnomalyClassifier()
        self.brief_generator = LLMAnalystBriefGenerator()

    def run_detection_pipeline(self, db: Session, window_hours: int = 24, use_tier1: bool = True) -> Dict[str, Any]:
        # 1. Fetch raw access logs from DB
        logs = db.query(models.AccessLog).order_by(models.AccessLog.timestamp.asc()).all()
        if not logs or len(logs) < 10:
            return {
                "status": "insufficient_data",
                "processed_events": len(logs) if logs else 0,
                "alerts_flagged": 0
            }

        # Convert to pandas DataFrame
        logs_data = []
        for log in logs:
            logs_data.append({
                "log_id": str(log.log_id),
                "entity_id": log.entity_id,
                "entity_type": log.entity_type,
                "timestamp": log.timestamp,
                "source_ip": log.source_ip,
                "geo_location": log.geo_location,
                "geo_lat": log.geo_lat,
                "geo_lon": log.geo_lon,
                "resource_accessed": log.resource_accessed,
                "auth_method": log.auth_method,
                "session_duration": log.session_duration,
                "command_sequence": log.command_sequence or [],
                "device_fingerprint": log.device_fingerprint or {},
                "status": log.status
            })

        df_logs = pd.DataFrame(logs_data)

        # 2. Feature Extraction
        df_features = self.feature_extractor.extract_features(df_logs, window_hours=window_hours)
        if df_features.empty:
            return {"status": "no_features", "processed_events": len(logs), "alerts_flagged": 0}

        feature_cols = self.feature_extractor.FEATURE_NAMES

        # 3. Tier 0 Isolation Forest Scoring & Calibration
        risk_scores_t0, is_anomaly_t0, threshold = self.tier0_detector.predict_risk_scores(
            df_features, feature_cols, target_budget_pct=settings.ALERT_BUDGET_PCT
        )

        # 4. Tier 1 Sequence Scoring & Ensemble Blending
        if use_tier1:
            risk_scores_t1 = self.tier1_detector.predict_sequence_scores(df_logs)
            unblended_risk_scores = self.tier1_detector.blend_ensemble(risk_scores_t0, risk_scores_t1)
        else:
            risk_scores_t1 = np.zeros_like(risk_scores_t0)
            unblended_risk_scores = risk_scores_t0

        # Cold-start confidence-weighted population blending setup
        cold_start_threshold = float(getattr(settings, "COLD_START_THRESHOLD", 50))
        entity_event_counts = df_logs["entity_id"].value_counts().to_dict()

        # Compute population average risk by entity_type
        df_logs_with_score = df_logs.copy()
        df_logs_with_score["unblended_risk"] = unblended_risk_scores
        pop_avg_by_type = df_logs_with_score.groupby("entity_type")["unblended_risk"].mean().to_dict()
        overall_pop_avg = float(unblended_risk_scores.mean()) if len(unblended_risk_scores) > 0 else 20.0

        # Apply cold-start blending
        final_risk_scores = np.zeros_like(unblended_risk_scores)
        confidence_scores = np.zeros_like(unblended_risk_scores)
        cold_start_flags = []

        for idx in range(len(df_features)):
            entity_id = df_features.iloc[idx]["entity_id"]
            entity_type = df_logs.iloc[idx].get("entity_type", "user") if idx < len(df_logs) else "user"
            evt_count = entity_event_counts.get(entity_id, 1)

            conf = min(1.0, float(evt_count) / cold_start_threshold)
            is_cold = conf < 1.0
            pop_avg = pop_avg_by_type.get(entity_type, overall_pop_avg)

            blended_score = conf * unblended_risk_scores[idx] + (1.0 - conf) * pop_avg
            final_risk_scores[idx] = blended_score
            confidence_scores[idx] = conf
            cold_start_flags.append(is_cold)

        # 5. Fit SHAP Attribution Engine on Tier 0 Model
        shap_engine = SHAPAttributionEngine(self.tier0_detector.model, feature_cols)

        # 6. Process Flagged Alerts (Risk Score >= Threshold)
        flagged_count = 0
        created_alerts = []

        for idx, row in df_features.iterrows():
            r_score = float(final_risk_scores[idx])
            t0_s = float(risk_scores_t0[idx])
            t1_s = float(risk_scores_t1[idx]) if len(risk_scores_t1) > idx else 0.0
            conf = float(confidence_scores[idx])
            is_cold = bool(cold_start_flags[idx])

            if r_score >= threshold:
                feat_row = df_features.iloc[[idx]]
                row_dict = row.to_dict()

                # Classification
                cat = self.classifier.classify_anomaly(row_dict)

                # SHAP attributions
                factors = shap_engine.get_feature_attributions(feat_row)

                # Natural language brief
                log_event = df_logs.iloc[idx].to_dict()
                evt_count = entity_event_counts.get(row["entity_id"], 1)
                cold_info = {
                    "cold_start_blended": is_cold,
                    "confidence": conf,
                    "event_count": evt_count
                }

                brief = self.brief_generator.generate_brief(
                    entity_id=row["entity_id"],
                    anomaly_type=cat,
                    risk_score=r_score,
                    top_factors=factors[:3],
                    event_details=log_event,
                    cold_start_info=cold_info
                )

                # Save alert to DB
                alert_obj = alert.AlertCreate(
                    entity_id=row["entity_id"],
                    timestamp=row["timestamp"],
                    risk_score=r_score,
                    anomaly_type=cat,
                    tier0_score=t0_s,
                    tier1_score=t1_s,
                    confidence_score=conf,
                    cold_start_blended=is_cold,
                    primary_factors=factors[:4],
                    llm_brief=brief,
                    status="OPEN"
                )

                crud.create_alert(db, alert_obj)
                flagged_count += 1

        return {
            "status": "success",
            "processed_events": len(logs),
            "alerts_flagged": flagged_count,
            "threshold_applied": round(threshold, 2),
            "alert_budget_pct": settings.ALERT_BUDGET_PCT
        }

    def rebaseline_tier0(self, db: Session, drift_window_days: int = None) -> Dict[str, Any]:
        """
        Refit Tier 0 Isolation Forest on a trailing window of data (default 7 days, configurable via DRIFT_WINDOW_DAYS)
        to adapt to evolving baseline behavior and concept drift. Logs re-baseline event to ModelMetadata table.
        """
        from datetime import datetime, timedelta
        import uuid

        window_days = drift_window_days or getattr(settings, "DRIFT_WINDOW_DAYS", 7)
        cutoff = datetime.utcnow() - timedelta(days=window_days)

        logs_query = db.query(models.AccessLog).filter(models.AccessLog.timestamp >= cutoff).order_by(models.AccessLog.timestamp.asc()).all()
        if len(logs_query) < 10:
            # Fallback to all logs if trailing window dataset is too small
            logs_query = db.query(models.AccessLog).order_by(models.AccessLog.timestamp.asc()).all()

        if not logs_query or len(logs_query) < 10:
            return {
                "status": "insufficient_data",
                "message": "Fewer than 10 events available for re-baselining",
                "training_events": len(logs_query) if logs_query else 0
            }

        logs_data = []
        for log in logs_query:
            logs_data.append({
                "log_id": str(log.log_id),
                "entity_id": log.entity_id,
                "entity_type": log.entity_type,
                "timestamp": log.timestamp,
                "source_ip": log.source_ip,
                "geo_location": log.geo_location,
                "geo_lat": log.geo_lat,
                "geo_lon": log.geo_lon,
                "resource_accessed": log.resource_accessed,
                "auth_method": log.auth_method,
                "session_duration": log.session_duration,
                "command_sequence": log.command_sequence or [],
                "device_fingerprint": log.device_fingerprint or {},
                "status": log.status
            })

        df_logs = pd.DataFrame(logs_data)
        df_features = self.feature_extractor.extract_features(df_logs, window_hours=24)
        if df_features.empty:
            return {"status": "no_features", "message": "Failed to extract feature vectors"}

        feature_cols = self.feature_extractor.FEATURE_NAMES
        version_str = f"v0_rolling_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"

        self.tier0_detector.fit(df_features, feature_cols, version=version_str)

        # Log re-baseline metadata to DB
        metadata_entry = models.ModelMetadata(
            model_id=str(uuid.uuid4()),
            model_tier="TIER_0",
            version=version_str,
            metrics={
                "training_samples": len(df_features),
                "drift_window_days": window_days,
                "cutoff_timestamp": cutoff.isoformat()
            },
            hyperparameters={
                "contamination": settings.TARGET_CONTAMINATION,
                "n_estimators": 100
            },
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(metadata_entry)
        db.commit()

        return {
            "status": "success",
            "model_version": version_str,
            "training_samples": len(df_features),
            "drift_window_days": window_days,
            "rebaselined_at": datetime.utcnow().isoformat()
        }
