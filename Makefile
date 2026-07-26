.PHONY: build up down seed run-detect demo test clean help

help:
	@echo "AI-Powered Behavioral Anomaly Detection System Commands:"
	@echo "  make build       - Build docker images for all services"
	@echo "  make up          - Start all services (PostgreSQL, Redis, MLflow, Backend, Frontend)"
	@echo "  make down        - Stop all running services"
	@echo "  make seed        - Generate synthetic security logs & populate database"
	@echo "  make run-detect  - Trigger feature engineering & anomaly detection pipeline"
	@echo "  make demo        - Generate synthetic demo dataset & run detection pipeline on demand"
	@echo "  make test        - Run backend test suite"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down -v

seed:
	docker-compose exec backend python -m scripts.seed_data

run-detect:
	curl -X POST "http://localhost:8000/api/v1/detection/run?window_hours=24&tier=1"

demo:
	docker-compose exec backend python -m app.ml.seed_and_detect

test:
	docker-compose exec backend pytest tests/
