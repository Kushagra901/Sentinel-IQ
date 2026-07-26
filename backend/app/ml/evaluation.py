import numpy as np
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.db import models
from app.config import settings

def compute_ground_truth_metrics(db: Session) -> Dict[str, Any]:
    """
    Computes real evaluation metrics against ground_truth_label stored in access_logs:
    1. Precision, Recall, and PR-AUC.
    2. Precision at target alert budget (top 1% events by risk score).
    3. Precision-Recall curve data points for visualization.
    4. Per-anomaly-type confusion matrix breakdown comparing predicted anomaly_type to ground truth.
    """
    logs = db.query(models.AccessLog).all()
    if not logs:
        return {
            "pr_auc": 0.0,
            "precision_at_1pct_budget": 0.0,
            "recall": 0.0,
            "false_positive_rate": 0.0,
            "pr_curve": [],
            "confusion_matrix": []
        }

    alerts = db.query(models.Alert).all()
    
    # Map entity_id -> highest alert risk_score & alert anomaly_type
    alert_map = {}
    for a in alerts:
        eid = a.entity_id
        if eid not in alert_map or a.risk_score > alert_map[eid]["risk_score"]:
            alert_map[eid] = {
                "risk_score": float(a.risk_score),
                "anomaly_type": a.anomaly_type
            }

    y_true = []
    y_scores = []
    log_records = []

    for log in logs:
        label = 1 if (log.ground_truth_label and log.ground_truth_label != "normal") else 0
        y_true.append(label)

        # Risk score assigned to log / entity
        if log.entity_id in alert_map:
            score = alert_map[log.entity_id]["risk_score"]
        else:
            score = 5.0 # Unflagged baseline score

        y_scores.append(score)
        log_records.append({
            "log": log,
            "label": label,
            "score": score,
            "anomaly_type": alert_map.get(log.entity_id, {}).get("anomaly_type", "Unflagged")
        })

    y_true = np.array(y_true)
    y_scores = np.array(y_scores)
    total_logs = len(y_true)
    total_positives = int(np.sum(y_true))
    total_negatives = total_logs - total_positives

    if total_positives == 0:
        return {
            "pr_auc": 1.0 if len(alerts) == 0 else 0.0,
            "precision_at_1pct_budget": 100.0 if len(alerts) == 0 else 0.0,
            "recall": 1.0,
            "false_positive_rate": 0.0,
            "pr_curve": [],
            "confusion_matrix": []
        }

    # 1. Precision at Target Alert Budget (top ALERT_BUDGET_PCT % events)
    budget_pct = getattr(settings, "ALERT_BUDGET_PCT", 1.0)
    top_k = max(1, int(total_logs * (budget_pct / 100.0)))
    top_indices = np.argsort(y_scores)[::-1][:top_k]
    tp_at_budget = int(np.sum(y_true[top_indices]))
    precision_at_budget = (tp_at_budget / top_k) * 100.0

    # Overall Recall at current alert threshold
    flagged_indices = np.where(y_scores >= 50.0)[0]
    if len(flagged_indices) == 0:
        flagged_indices = top_indices

    tp_flagged = int(np.sum(y_true[flagged_indices]))
    fp_flagged = len(flagged_indices) - tp_flagged
    recall = (tp_flagged / total_positives) if total_positives > 0 else 0.0
    fpr = (fp_flagged / total_negatives) if total_negatives > 0 else 0.0

    # 2. Precision-Recall Curve Calculation
    thresholds = np.linspace(0, 100, 21)
    pr_curve_points = []
    precisions = []
    recalls = []

    for t in thresholds:
        preds = (y_scores >= t).astype(int)
        tp = int(np.sum((preds == 1) & (y_true == 1)))
        fp = int(np.sum((preds == 1) & (y_true == 0)))
        fn = int(np.sum((preds == 0) & (y_true == 1)))

        p = tp / (tp + fp) if (tp + fp) > 0 else 1.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0

        precisions.append(p)
        recalls.append(r)
        pr_curve_points.append({
            "threshold": round(float(t), 1),
            "precision": round(float(p * 100.0), 1),
            "recall": round(float(r * 100.0), 1)
        })

    # Sort by recall for trapezoidal area under PR curve (PR-AUC)
    sorted_pairs = sorted(zip(recalls, precisions), key=lambda x: x[0])
    r_arr = np.array([x[0] for x in sorted_pairs])
    p_arr = np.array([x[1] for x in sorted_pairs])
    trapz_fn = getattr(np, "trapezoid", getattr(np, "trapz", None))
    pr_auc = float(trapz_fn(p_arr, r_arr))
    pr_auc = max(0.0, min(1.0, pr_auc))

    # 3. Per-Anomaly-Type Confusion Matrix
    cat_counts = {}
    for log in logs:
        if log.ground_truth_label and log.ground_truth_label != "normal":
            cat = log.ground_truth_label
            if cat not in cat_counts:
                cat_counts[cat] = {"category": cat, "true_positives": 0, "false_positives": 0, "total_alerts": 0}

    for a in alerts:
        cat = a.anomaly_type
        if cat not in cat_counts:
            cat_counts[cat] = {"category": cat, "true_positives": 0, "false_positives": 0, "total_alerts": 0}
        
        cat_counts[cat]["total_alerts"] += 1
        eid = a.entity_id
        matching_logs = [l for l in logs if l.entity_id == eid]
        has_ground_truth_anomaly = any(l.ground_truth_label and l.ground_truth_label != "normal" for l in matching_logs)
        
        if has_ground_truth_anomaly:
            cat_counts[cat]["true_positives"] += 1
        else:
            cat_counts[cat]["false_positives"] += 1

    confusion_matrix = []
    for cat, data in cat_counts.items():
        tp = data["true_positives"]
        total = data["total_alerts"]
        acc = (tp / total * 100.0) if total > 0 else 0.0
        confusion_matrix.append({
            "category": cat,
            "true_positives": tp,
            "false_positives": data["false_positives"],
            "total_alerts": total,
            "accuracy_pct": round(acc, 1)
        })

    return {
        "pr_auc": round(pr_auc, 3),
        "precision_at_1pct_budget": round(precision_at_budget, 1),
        "recall": round(recall, 3),
        "false_positive_rate": round(fpr, 4),
        "pr_curve": pr_curve_points,
        "confusion_matrix": confusion_matrix
    }
