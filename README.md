# AI-Powered Behavioral Anomaly Detection System for Cybersecurity

A submission-ready, production-grade AI/ML security analytics system designed to model user & entity behavioral baselines (UEBA), detect intrusions and credential misuse in real-time, classify complex attack patterns, and deliver explainable natural-language briefs for SOC analysts.

---

## Key Features & Architectural Highlights
1. **Dual-Tier ML Architecture**:
   - **Tier 0 Baseline**: Non-parametric Isolation Forest for rapid tabular feature anomaly scoring with isotonic risk score calibration (0–100).
   - **Tier 1 Sequence Model**: PyTorch GRU network evaluating temporal command sequence transitions and entity-resource access graphs.
2. **Explainability Differentiator Layer**:
   - **SHAP Attribution Engine**: Calculates exact mathematical feature contributions for every flagged alert.
   - **LLM Natural-Language Brief Generator**: Translates raw feature attributions into natural-language briefs (*What Happened*, *Why Anomalous*, *Recommended SOC Action*) with a deterministic rule-based fallback.
3. **Realistic SOC Alert Budgeting**:
   - Calibrated scoring engine dynamically locks alerts to a target ~1.0% analyst budget to eliminate alert fatigue.
4. **Comprehensive Synthetic Security Generator**:
   - Simulates 8 granular attack patterns (*Brute Force*, *Impossible Travel*, *Credential Stuffing*, *Lateral Movement*, *Device Spoofing*, *Low-and-Slow Exfiltration*, *Insider Drift*, and *Normal Baselines*) with hidden ground-truth labels.
5. **Interactive Dark-Mode SOC Dashboard**:
   - Next.js 14 + Tailwind + shadcn/ui interface featuring ranked alert queues, risk score gauges, feature attribution charts, entity timeline history, and analyst feedback controls.

---

## Quick Start (Local Docker Orchestration)

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (optional for local non-containerized testing)

### Single-Command Setup
```bash
# 1. Clone repository & copy environment template
cp .env.example .env

# 2. Launch full stack via Docker Compose
docker-compose up --build -d

# 3. Generate synthetic data & populate DB
docker-compose exec backend python -m app.ml.generator --entities 100 --events 10000

# 4. Trigger anomaly detection & feature engineering
curl -X POST "http://localhost:8000/api/v1/detection/run?window_hours=24&tier=1"
```

### Access Ports & Services
- **Next.js SOC Dashboard**: [http://localhost:3000](http://localhost:3000)
- **FastAPI OpenAPI Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **MLflow Dashboard**: [http://localhost:5000](http://localhost:5000)
- **PostgreSQL**: `localhost:5432` (`cyber_anomaly_db`)
- **Redis**: `localhost:6379`

---

## License
MIT License - Developed for Hackathon & Security Analytics Research.
