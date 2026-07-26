from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from contextlib import asynccontextmanager
from app.database import engine, Base, SessionLocal
from app.api.v1.endpoints import data, detection, alerts, entities, metrics

# Initialize Database Tables
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"[Startup Warning] Could not connect to DB for table creation: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup hook: Seed demo dataset and run detection if DB is empty
    try:
        from app.ml.seed_and_detect import seed_demo_data_if_empty
        db = SessionLocal()
        try:
            seed_demo_data_if_empty(db)
        finally:
            db.close()
    except Exception as e:
        print(f"[Startup Warning] Auto-seed failed: {e}")
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Enable CORS for Next.js Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow local Next.js frontend dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(data.router, prefix=f"{settings.API_V1_STR}/data", tags=["Data Generation & Ingestion"])
app.include_router(detection.router, prefix=f"{settings.API_V1_STR}/detection", tags=["Behavioral Anomaly Detection Engine"])
app.include_router(alerts.router, prefix=f"{settings.API_V1_STR}/alerts", tags=["SOC Alert Queue Management"])
app.include_router(entities.router, prefix=f"{settings.API_V1_STR}/entities", tags=["Entity Timeline & UEBA Baselines"])
app.include_router(metrics.router, prefix=f"{settings.API_V1_STR}/metrics", tags=["System & Model Metrics"])

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME, "version": settings.VERSION}
