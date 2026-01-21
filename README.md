# API Project - Etapa 0: Fundaciones

API RESTful construida con FastAPI, PostgreSQL y Docker.

## 🏗️ Arquitectura

```
.
├── app/
│   ├── main.py              # Punto de entrada de la aplicación
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py        # Configuración centralizada
│   ├── api/                 # Endpoints de la API
│   ├── models/              # Modelos SQLAlchemy
│   ├── schemas/             # Schemas Pydantic
│   └── services/            # Lógica de negocio
├── tests/                   # Tests con pytest
├── docker-compose.yml       # Orquestación de servicios
├── Dockerfile               # Imagen de la aplicación
├── pyproject.toml           # Dependencias y configuración
└── .github/workflows/       # CI/CD con GitHub Actions
```

### Stack Tecnológico

- **Framework**: FastAPI 0.109+
- **Base de datos**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0
- **Migraciones**: Alembic
- **Testing**: Pytest + Coverage
- **Linting**: Ruff, Black, isort
- **Type checking**: MyPy
- **Containerización**: Docker + Docker Compose

## 🚀 Quick Start

### Prerequisitos

- Docker y Docker Compose
- Python 3.11+ (para desarrollo local)
- Poetry (opcional, para desarrollo local)

### Instalación

1. Clonar el repositorio:
```bash
git clone <repository-url>
cd <project-name>
```

2. Crear archivo de variables de entorno:
```bash
cp .env.example .env
```

3. Levantar los servicios:
```bash
docker compose up --build
```

La API estará disponible en:
- **API**: http://localhost:8000
- **Documentación interactiva**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Verificación

```bash
# Health check
curl http://localhost:8000/health

# Root endpoint
curl http://localhost:8000/

# API v1
curl http://localhost:8000/api/v1/
```

## 🧪 Testing

### Ejecutar tests dentro del container

```bash
docker compose exec app pytest
```

### Tests con coverage

```bash
docker compose exec app pytest --cov --cov-report=html
```

### Desarrollo local (con Poetry)

```bash
# Instalar dependencias
poetry install

# Ejecutar tests
poetry run pytest

# Coverage
poetry run pytest --cov --cov-report=term-missing
```

## 🔧 Desarrollo

### Linting y formateo

```bash
# Ruff (linting)
docker compose exec app ruff check .

# Black (formateo)
docker compose exec app black .

# isort (ordenar imports)
docker compose exec app isort .

# Todos juntos
docker compose exec app ruff check . && \
  docker compose exec app black . && \
  docker compose exec app isort .
```

### Pre-commit hooks (opcional)

```bash
# Instalar hooks
poetry run pre-commit install

# Ejecutar manualmente
poetry run pre-commit run --all-files
```

### Type checking

```bash
docker compose exec app mypy app/
```

## 📝 Variables de Entorno

| Variable | Descripción | Default |
|----------|-------------|---------|
| `ENVIRONMENT` | Entorno de ejecución | `development` |
| `DEBUG` | Modo debug | `True` |
| `SECRET_KEY` | Clave secreta | - |
| `DATABASE_URL` | URL de conexión a PostgreSQL | `postgresql://...` |
| `POSTGRES_USER` | Usuario de PostgreSQL | `postgres` |
| `POSTGRES_PASSWORD` | Contraseña de PostgreSQL | `postgres` |
| `POSTGRES_DB` | Nombre de la base de datos | `app_db` |
| `API_V1_PREFIX` | Prefijo de la API v1 | `/api/v1` |
| `PROJECT_NAME` | Nombre del proyecto | `API Project` |

## 🔄 CI/CD

GitHub Actions ejecuta automáticamente en cada push/PR:

1. **Lint**: Ruff, Black, isort
2. **Tests**: Pytest con coverage
3. **Upload coverage**: Codecov (opcional)

Ver configuración en `.github/workflows/ci.yml`

## 📦 Comandos útiles

```bash
# Reconstruir containers
docker compose up --build

# Ver logs
docker compose logs -f app

# Acceder al shell del container
docker compose exec app bash

# Detener servicios
docker compose down

# Eliminar volúmenes (⚠️ borra datos)
docker compose down -v

# Ejecutar migraciones (cuando estén configuradas)
docker compose exec app alembic upgrade head
```

