🌐 [English](README.md) · **Español**

# Ciclovías CABA — Análisis de infraestructura ciclista

[![CI](https://github.com/Mrcipo/ciclovias-caba-analisis/actions/workflows/ci.yml/badge.svg)](https://github.com/Mrcipo/ciclovias-caba-analisis/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.161-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Pipeline ETL y API REST para analizar la red de ciclovías de la Ciudad de Buenos Aires (CABA).
Un CSV de tramos de ciclovías pasa por las capas raw → staging → modelo dimensional en PostgreSQL, y
diez preguntas de negocio (cobertura territorial, estado de la red, tipos de calle, evolución…) se
responden con vistas SQL expuestas mediante FastAPI. Un dashboard opcional en Streamlit consume la API.

## Arquitectura

```mermaid
flowchart LR
    CSV[/CSV de ciclovías/] --> RAW[raw_ciclovias<br/>tal cual se cargó]
    RAW --> STG[staging<br/>normalizado + flags de calidad]
    CAT[(category_catalog)] -.-> STG
    STG --> MARTS[dimensiones + fact_ciclovias_segments]
    MARTS --> VIEWS[11 vistas SQL<br/>una por pregunta + resumen]
    VIEWS --> API[FastAPI /api/v1]
    API --> ST[Dashboard Streamlit]
    API --> HC[/health + chequeos de calidad/]
```

| Etapa | Código | Qué hace |
|-------|--------|----------|
| Raw | `etl/load_raw.py` | Carga el CSV fila por fila en `raw_ciclovias` y registra la corrida en `etl_runs`. |
| Staging | `etl/transform_staging.py` | Recorta y pasa a minúsculas los textos, convierte longitudes a número, mapea categorías con `category_catalog` y marca filas inválidas (por ejemplo, sin nombre). |
| Marts | `etl/transform_marts.py` | Arma las dimensiones de comuna, barrio, calle y tipo de ciclovía y la tabla `fact_ciclovias_segments`. |
| Vistas | `etl/vistas_marts.py` | Una vista SQL por pregunta de negocio más un resumen general. |
| Orquestación | `etl/run_pipeline.py` | Ejecuta todas las etapas para un CSV: `python -m etl.run_pipeline <csv>`. |
| API | `app/` | Endpoints analíticos, endpoints de ETL (subir un CSV, listar corridas, reporte de calidad de staging) y `/health`. |

## Inicio rápido (Docker)

Requisitos: Docker con Compose, `make` y el CSV de ciclovías (**no** está incluido en el repo).

```bash
cp .env.example .env
mkdir -p data && cp /ruta/a/ciclovias.csv data/ciclovias.csv

make up         # API + PostgreSQL
make migrate    # alembic upgrade head
make etl        # raw -> staging -> marts -> vistas (por defecto CSV=data/ciclovias.csv)
make health
```

Después abrí `http://localhost:8000/docs` para ver la documentación interactiva.

El loader espera estas columnas (los nombres se pasan a minúsculas y se normalizan al cargar):
`tipo, nombre, estado, extension_km, comuna, barrio, ubicacion, geometry`.
`tests/data/ciclovias_sample.csv` es un ejemplo de cinco filas con ese formato.

### Sin Docker

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ciclovias_caba_db
alembic upgrade head
python -m etl.run_pipeline data/ciclovias.csv
uvicorn app.main:app --reload
```

## API

URL base: `http://localhost:8000/api/v1`

| # | Pregunta | Endpoint |
|---|----------|----------|
| – | Resumen ejecutivo | `GET /analytics/resumen` |
| 1 | Desigualdad territorial en la cobertura | `GET /analytics/preguntas/1/desigualdad-territorial` |
| 2 | Barrios con peor acceso | `GET /analytics/preguntas/2/barrios-peor-acceso` |
| 3 | Estado de la red | `GET /analytics/preguntas/3/estado-red` |
| 4 | Continuidad / fragmentación de la red | `GET /analytics/preguntas/4/continuidad-red` |
| 5 | Tipos de calle con ciclovías | `GET /analytics/preguntas/5/tipo-calle-ciclovias` |
| 6 | Riesgo según el sentido de circulación | `GET /analytics/preguntas/6/riesgo-sentido` |
| 7 | Distribución lado izquierdo / derecho | `GET /analytics/preguntas/7/lado-ciclovias` |
| 8 | Integración con transporte pesado | `GET /analytics/preguntas/8/integracion-tp` |
| 9 | Evolución histórica | `GET /analytics/preguntas/9/evolucion-historica` |
| 10 | Calles con mayor densidad | `GET /analytics/preguntas/10/calles-alta-densidad` |

Los endpoints de ETL están bajo `/etl` (`POST /etl/ingest/ciclovias`, `GET /etl/runs`,
`POST /etl/staging/transform/{run_id}`, `GET /etl/staging/quality-report/{run_id}`).
El detalle de campos por pregunta está en [docs/RESULTADOS.md](docs/RESULTADOS.md) y se incluye una
colección de Postman (`postman_collection.json`).

## Dashboard Streamlit (opcional)

```bash
pip install streamlit plotly requests
streamlit run streamlit_app.py
```

La URL base de la API se puede cambiar desde la barra lateral (por defecto `API_BASE` o
`http://localhost:8000/api/v1`).

## Tests

```bash
make test       # dentro de Docker, contra una test_db separada
# o localmente:
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/test_db pytest
```

66 tests cubren el loader raw, la normalización de staging, el modelo dimensional, los chequeos de
calidad de datos, los endpoints analíticos y una corrida completa del pipeline con el CSV de ejemplo.
La suite borra y recrea el esquema, así que se niega a correr si el nombre de la base no contiene
`test`. En CI además se verifica que las migraciones se apliquen sobre una base vacía y se corre
`ruff` (por ahora solo reglas de pyflakes).

## Limitaciones conocidas

Los datos de origen tienen huecos que limitan algunas respuestas: por ejemplo, la mayoría de los tramos
no tiene un estado utilizable, por lo que las métricas de estado de la red son aproximadas, y el dataset
es una única foto, no una serie temporal. Ver [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) y
[docs/DATA_QUALITY_REPORT.md](docs/DATA_QUALITY_REPORT.md).

## Estructura

```
app/             App FastAPI: routers, modelos, schemas, health y calidad de datos
etl/             loader raw, transformaciones staging + marts, vistas SQL, run_pipeline
alembic/         migraciones de base de datos
tests/           suite de pytest + CSV de ejemplo
docs/            resultados, limitaciones, calidad de datos, guía de la API; docs/history/ = notas por etapa
scripts/dev/     scripts ad hoc usados al construir cada etapa
streamlit_app.py dashboard opcional
```

## Licencia

Publicado bajo la [Licencia MIT](LICENSE).
