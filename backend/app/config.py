import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI-Powered Behavioral Anomaly Detection"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "cyber_anomaly_db")
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: str = os.getenv("POSTGRES_PORT", "5432")
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )
    
    # Redis Cache & Stream
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_URL: str = os.getenv("REDIS_URL", f"redis://{REDIS_HOST}:{REDIS_PORT}/0")
    
    # ML & Detection Controls
    ALERT_BUDGET_PCT: float = float(os.getenv("ALERT_BUDGET_PCT", "1.0")) # top 1% alert budget
    TARGET_CONTAMINATION: float = float(os.getenv("TARGET_CONTAMINATION", "0.015"))
    COLD_START_THRESHOLD: int = int(os.getenv("COLD_START_THRESHOLD", "50"))
    DRIFT_WINDOW_DAYS: int = int(os.getenv("DRIFT_WINDOW_DAYS", "7"))
    
    # LLM Brief Settings
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    ENABLE_LLM_BRIEF: bool = os.getenv("ENABLE_LLM_BRIEF", "true").lower() == "true"
    
    # MLflow
    MLFLOW_TRACKING_URI: str = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")

    class Config:
        case_sensitive = True

settings = Settings()
