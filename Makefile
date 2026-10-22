.PHONY: help up down logs migrate etl test demo health install clean streamlit

# Color outputs
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m

# Project
PROJECT_NAME := ciclovias-caba-analisis
DOCKER_IMAGE := $(PROJECT_NAME):latest
DOCKER_COMPOSE := docker compose
CSV ?= data/ciclovias.csv

help:
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  $(PROJECT_NAME) - Runbook de Ejecución$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(GREEN)Comandos Disponibles:$(NC)"
	@echo ""
	@echo "  $(YELLOW)make up$(NC)          Iniciar servicios (Docker Compose)"
	@echo "  $(YELLOW)make down$(NC)        Detener servicios"
	@echo "  $(YELLOW)make restart$(NC)     Reiniciar servicios"
	@echo "  $(YELLOW)make install$(NC)     Instalar dependencias"
	@echo ""
	@echo "$(GREEN)Ejecución:$(NC)"
	@echo ""
	@echo "  $(YELLOW)make migrate$(NC)     Crear/actualizar esquema (alembic upgrade head)"
	@echo "  $(YELLOW)make etl$(NC)         Ejecutar pipeline ETL (CSV=data/ciclovias.csv)"
	@echo "  $(YELLOW)make test$(NC)        Ejecutar tests (pytest)"
	@echo "  $(YELLOW)make test-cov$(NC)    Tests con coverage"
	@echo "  $(YELLOW)make demo$(NC)        Ejecutar demo interactiva (ETAPA 5)"
	@echo "  $(YELLOW)make health$(NC)      Verificar salud del sistema"
	@echo "  $(YELLOW)make streamlit$(NC)   Ejecutar demo Streamlit"
	@echo ""
	@echo "$(GREEN)Logs & Debug:$(NC)"
	@echo ""
	@echo "  $(YELLOW)make logs$(NC)        Ver logs en vivo"
	@echo "  $(YELLOW)make shell$(NC)       Acceder a shell del container"
	@echo "  $(YELLOW)make db-shell$(NC)    Acceder a PostgreSQL"
	@echo ""
	@echo "$(GREEN)Limpieza:$(NC)"
	@echo ""
	@echo "  $(YELLOW)make clean$(NC)       Eliminar containers y volúmenes"
	@echo "  $(YELLOW)make build$(NC)       Rebuild imagen Docker"
	@echo ""
	@echo "$(GREEN)Endpoints:$(NC)"
	@echo ""
	@echo "  API:         http://localhost:8000"
	@echo "  Swagger:     http://localhost:8000/docs"
	@echo "  ReDoc:       http://localhost:8000/redoc"
	@echo "  Health:      http://localhost:8000/health"
	@echo ""

# Docker operations
up:
	@echo "$(GREEN)▶ Iniciando servicios...$(NC)"
	@$(DOCKER_COMPOSE) up -d
	@echo "$(GREEN)✓ Servicios iniciados$(NC)"
	@echo "  Esperando ~20 segundos para inicialización..."
	@sleep 20
	@$(MAKE) health

down:
	@echo "$(YELLOW)■ Deteniendo servicios...$(NC)"
	@$(DOCKER_COMPOSE) down
	@echo "$(GREEN)✓ Servicios detenidos$(NC)"

restart: down up
	@echo "$(GREEN)✓ Servicios reiniciados$(NC)"

build:
	@echo "$(GREEN)▶ Rebuilding imagen Docker...$(NC)"
	@$(DOCKER_COMPOSE) build --no-cache
	@echo "$(GREEN)✓ Imagen reconstruida$(NC)"

# Installation
install:
	@echo "$(GREEN)▶ Instalando dependencias...$(NC)"
	@pip install -r requirements-dev.txt
	@echo "$(GREEN)✓ Dependencias instaladas$(NC)"

# Database schema
migrate:
	@echo "$(GREEN)▶ Aplicando migraciones...$(NC)"
	@$(DOCKER_COMPOSE) exec -T app alembic upgrade head

# ETL Operations
etl:
	@echo "$(GREEN)▶ Ejecutando ETL Pipeline...$(NC)"
	@$(DOCKER_COMPOSE) exec -T app python -m etl.run_pipeline $(CSV)
	@echo "$(GREEN)✓ ETL completado$(NC)"

# Testing
# Tests run against a separate test_db (the suite drops and recreates the schema)
TEST_DATABASE_URL := postgresql://postgres:postgres@db:5432/test_db

test-db:
	@$(DOCKER_COMPOSE) exec -T db psql -U postgres -tAc "SELECT 1 FROM pg_database WHERE datname='test_db'" | grep -q 1 \
		|| $(DOCKER_COMPOSE) exec -T db createdb -U postgres test_db

test: test-db
	@echo "$(GREEN)▶ Ejecutando tests...$(NC)"
	@$(DOCKER_COMPOSE) exec -T -e DATABASE_URL=$(TEST_DATABASE_URL) app pytest tests/ -v --tb=short

test-cov: test-db
	@echo "$(GREEN)▶ Ejecutando tests con coverage...$(NC)"
	@$(DOCKER_COMPOSE) exec -T -e DATABASE_URL=$(TEST_DATABASE_URL) app pytest tests/ -v --cov=app --cov-report=term-missing

# Demo
demo:
	@echo "$(GREEN)▶ Ejecutando demo ETAPA 5...$(NC)"
	@$(DOCKER_COMPOSE) exec -T app python -m scripts.dev.demo_etapa5

streamlit:
	@echo "$(GREEN)▶ Iniciando Streamlit Demo...$(NC)"
	@streamlit run streamlit_app.py

# Health checks
health:
	@echo "$(BLUE)▶ Verificando salud del sistema...$(NC)"
	@sleep 2
	@curl -s http://localhost:8000/health | jq . || echo "$(RED)✗ API no disponible$(NC)"

# Logs
logs:
	@echo "$(BLUE)▶ Logs en vivo (Ctrl+C para salir)...$(NC)"
	@$(DOCKER_COMPOSE) logs -f app

# Shell access
shell:
	@echo "$(BLUE)▶ Abriendo shell en container...$(NC)"
	@$(DOCKER_COMPOSE) exec app bash

db-shell:
	@echo "$(BLUE)▶ Conectando a PostgreSQL...$(NC)"
	@$(DOCKER_COMPOSE) exec db psql -U postgres -d ciclovias_caba_db

# Cleanup
clean:
	@echo "$(YELLOW)⚠  Limpiando containers y volúmenes...$(NC)"
	@$(DOCKER_COMPOSE) down -v
	@rm -f logs/app.log
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "$(GREEN)✓ Limpieza completada$(NC)"

# API requests (examples)
api-resumen:
	@echo "$(BLUE)▶ Obteniendo resumen...$(NC)"
	@curl -s http://localhost:8000/api/v1/analytics/resumen | jq .

api-pregunta-1:
	@echo "$(BLUE)▶ Pregunta 1: Desigualdad territorial...$(NC)"
	@curl -s "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?limit=5" | jq .

# Quick start (all-in-one)
quickstart: up migrate etl health
	@echo ""
	@echo "$(GREEN)╔════════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(GREEN)║  $(PROJECT_NAME) - Quick Start Completado ✓                 $(NC)"
	@echo "$(GREEN)╚════════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(BLUE)Próximos pasos:$(NC)"
	@echo "  1. Explorar API:  $(YELLOW)make api-resumen$(NC)"
	@echo "  2. Ver demos:     $(YELLOW)make demo$(NC)"
	@echo "  3. Swagger docs:  $(YELLOW)http://localhost:8000/docs$(NC)"
	@echo ""

.PHONY: quickstart api-pregunta-1 api-resumen clean db-shell shell logs health streamlit demo test-cov test etl install build restart down up
	rm -rf .coverage

migrate: ## Ejecutar migraciones
	docker compose exec app alembic upgrade head

migrate-create: ## Crear nueva migración
	docker compose exec app alembic revision --autogenerate -m "$(msg)"