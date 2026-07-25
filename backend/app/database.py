from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import redis
from app.config import settings

# Database Engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Redis Client Instance
def get_redis():
    try:
        client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
        return client
    except Exception as e:
        print(f"Warning: Redis connection failed: {e}")
        return None
