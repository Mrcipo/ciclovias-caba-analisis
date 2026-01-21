.PHONY: help build up down restart logs test lint format clean

help: ## Mostrar este mensaje de ayuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Construir los containers
	docker compose build

up: ## Levantar los servicios
	docker compose up -d

down: ## Detener los servicios
	docker compose down

restart: down up ## Reiniciar los servicios

logs: ## Ver logs de la aplicación
	docker compose logs -f app

logs-all: ## Ver logs de todos los servicios
	docker compose logs -f

test: ## Ejecutar tests
	docker compose exec app pytest -v

test-cov: ## Ejecutar tests con coverage
	docker compose exec app pytest --cov --cov-report=term-missing --cov-report=html

lint: ## Ejecutar linters
	docker compose exec app ruff check .
	docker compose exec app black --check .
	docker compose exec app isort --check-only .

format: ## Formatear código
	docker compose exec app ruff check . --fix
	docker compose exec app black .
	docker compose exec app isort .

shell: ## Abrir shell en el container
	docker compose exec app bash

db-shell: ## Abrir shell de PostgreSQL
	docker compose exec db psql -U postgres -d app_db

clean: ## Limpiar containers y volúmenes
	docker compose down -v
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage

migrate: ## Ejecutar migraciones
	docker compose exec app alembic upgrade head

migrate-create: ## Crear nueva migración
	docker compose exec app alembic revision --autogenerate -m "$(msg)"