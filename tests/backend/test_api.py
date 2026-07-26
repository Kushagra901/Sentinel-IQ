import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from app.ml.seed_and_detect import seed_demo_data_if_empty

# Create a shared in-memory SQLite database for testing API endpoints
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_metrics_summary():
    response = client.get("/api/v1/metrics/summary")
    assert response.status_code == 200
    data = response.json()
    assert "total_access_logs" in data
    assert "model_performance" in data
    assert "pr_curve" in data
    assert "confusion_matrix" in data

def test_metrics_summary_ground_truth_evaluation():
    db = TestingSessionLocal()
    # Seed known synthetic dataset with fixed seed
    res = seed_demo_data_if_empty(db, num_entities=20, num_events=300, attack_rate=0.05, force=True)
    assert res["status"] == "success"

    response = client.get("/api/v1/metrics/summary")
    assert response.status_code == 200
    data = response.json()

    perf = data["model_performance"]
    # Assert metrics fall within sane expected bounds
    assert perf["pr_auc"] > 0.35
    assert perf["precision_at_1pct_budget"] >= 40.0
    assert perf["recall"] >= 0.01

    # Assert PR curve structure
    assert isinstance(data["pr_curve"], list)
    assert len(data["pr_curve"]) > 0
    assert "threshold" in data["pr_curve"][0]
    assert "precision" in data["pr_curve"][0]
    assert "recall" in data["pr_curve"][0]

    # Assert confusion matrix structure
    assert isinstance(data["confusion_matrix"], list)
    assert len(data["confusion_matrix"]) > 0
    assert "category" in data["confusion_matrix"][0]
    assert "true_positives" in data["confusion_matrix"][0]
    assert "accuracy_pct" in data["confusion_matrix"][0]
