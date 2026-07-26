from typing import Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.db import models
from app.ml.evaluation import compute_ground_truth_metrics

router = APIRouter()

@router.get("/summary", response_model=Dict[str, Any])
def get_metrics_summary(db: Session = Depends(get_db)):
    """
    Retrieve model evaluation metrics, detection precision/recall breakdown,
    alert budget consumption, PR curve points, and confusion matrix breakdown.
    """
    total_logs = db.query(models.AccessLog).count()
    total_alerts = db.query(models.Alert).count()
    total_entities = db.query(models.Entity).count()
    accepted_alerts = db.query(models.Alert).filter(models.Alert.status == "ACCEPTED").count()
    rejected_alerts = db.query(models.Alert).filter(models.Alert.status == "REJECTED").count()

    alert_rate_pct = (total_alerts / max(1, total_logs)) * 100.0

    eval_metrics = compute_ground_truth_metrics(db)

    # If analyst feedback exists, factor analyst acceptance rate into precision
    if (accepted_alerts + rejected_alerts) > 0:
        analyst_precision = (accepted_alerts / (accepted_alerts + rejected_alerts)) * 100.0
        eval_metrics["precision_at_1pct_budget"] = round(analyst_precision, 1)

    return {
        "total_access_logs": total_logs,
        "total_entities_monitored": total_entities,
        "total_alerts_generated": total_alerts,
        "alert_budget_rate_pct": round(alert_rate_pct, 2),
        "target_alert_budget_pct": 1.0,
        "feedback_counts": {
            "accepted_true_positives": accepted_alerts,
            "rejected_false_positives": rejected_alerts,
            "open_investigations": max(0, total_alerts - (accepted_alerts + rejected_alerts))
        },
        "model_performance": {
            "pr_auc": eval_metrics["pr_auc"],
            "precision_at_1pct_budget": eval_metrics["precision_at_1pct_budget"],
            "recall": eval_metrics["recall"],
            "false_positive_rate": eval_metrics["false_positive_rate"]
        },
        "pr_curve": eval_metrics["pr_curve"],
        "confusion_matrix": eval_metrics["confusion_matrix"]
    }
