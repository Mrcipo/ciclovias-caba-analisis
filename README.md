🌐 **English** · [Español](README.es.md)

# Ciclovías CABA — Bike Lane Infrastructure Analysis

[![CI](https://github.com/Mrcipo/ciclovias-caba-analisis/actions/workflows/ci.yml/badge.svg)](https://github.com/Mrcipo/ciclovias-caba-analisis/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.161-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

ETL pipeline and REST API that analyse the bike lane network of the City of Buenos Aires (CABA).
A CSV of bike lane segments goes through raw → staging → dimensional model layers in PostgreSQL, and
ten business questions (territorial coverage, network status, street types, history…) are answered by
SQL views exposed through FastAPI. An optional Streamlit dashboard consumes the API.

## Architecture

```mermaid
flowchart LR
    CSV[/ciclovias CSV/] --> RAW[raw_ciclovias<br/>as loaded]
    RAW --> STG[staging<br/>normalised + quality flags]
    CAT[(category_catalog)] -.-> STG
    STG --> MARTS[dimensions + fact_ciclovias_segments]
    MARTS --> VIEWS[11 SQL views<br/>one per question + summary]
    VIEWS --> API[FastAPI /api/v1]
    API --> ST[Streamlit dashboard]
    API --> HC[/health + data quality checks/]
```

| Stage | Code | What it does |
|-------|------|--------------|
| Raw | `etl/load_raw.py` | Loads the CSV row by row into `raw_ciclovias` and records the run in `etl_runs`. |
| Staging | `etl/transform_staging.py` | Trims and lowercases text, coerces lengths to numbers, maps categories through `category_catalog` and flags invalid rows (e.g. missing name). |
| Marts | `etl/transform_marts.py` | Builds comuna, barrio, street and lane-type dimensions and the `fact_ciclovias_segments` table. |
| Views | `etl/vistas_marts.py` | One SQL view per business question plus a general summary. |
| Orchestration | `etl/run_pipeline.py` | Runs every stage for one CSV: `python -m etl.run_pipeline <csv>`. |
| API | `app/` | Analytics endpoints, ETL endpoints (upload a CSV, list runs, staging quality report) and `/health`. |

## Quick start (Docker)

Requirements: Docker with Compose, `make`, and the bike lane CSV (it is **not** included in the repo).

```bash
cp .env.example .env
mkdir -p data && cp /path/to/ciclovias.csv data/ciclovias.csv

make up         # API + PostgreSQL
make migrate    # alembic upgrade head
make etl        # raw -> staging -> marts -> views (CSV=data/ciclovias.csv by default)
make health
```

Then open `http://localhost:8000/docs` for the interactive API docs.

The loader expects these columns (names are lowercased and normalised on load):
`tipo, nombre, estado, extension_km, comuna, barrio, ubicacion, geometry`.
`tests/data/ciclovias_sample.csv` is a five-row example with that shape.

### Without Docker

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ciclovias_caba_db
alembic upgrade head
python -m etl.run_pipeline data/ciclovias.csv
uvicorn app.main:app --reload
```

## API

Base URL: `http://localhost:8000/api/v1`

| # | Question | Endpoint |
|---|----------|----------|
| – | Executive summary | `GET /analytics/resumen` |
| 1 | Territorial inequality in coverage | `GET /analytics/preguntas/1/desigualdad-territorial` |
| 2 | Neighbourhoods with the worst access | `GET /analytics/preguntas/2/barrios-peor-acceso` |
| 3 | Network status | `GET /analytics/preguntas/3/estado-red` |
| 4 | Network continuity / fragmentation | `GET /analytics/preguntas/4/continuidad-red` |
| 5 | Street types with bike lanes | `GET /analytics/preguntas/5/tipo-calle-ciclovias` |
| 6 | Risk by traffic direction | `GET /analytics/preguntas/6/riesgo-sentido` |
| 7 | Left / right side distribution | `GET /analytics/preguntas/7/lado-ciclovias` |
| 8 | Integration with heavy transport | `GET /analytics/preguntas/8/integracion-tp` |
| 9 | Historical evolution | `GET /analytics/preguntas/9/evolucion-historica` |
| 10 | Streets with the highest density | `GET /analytics/preguntas/10/calles-alta-densidad` |

ETL endpoints live under `/etl` (`POST /etl/ingest/ciclovias`, `GET /etl/runs`,
`POST /etl/staging/transform/{run_id}`, `GET /etl/staging/quality-report/{run_id}`).
Field-level details per question are in [docs/RESULTADOS.md](docs/RESULTADOS.md) and a Postman collection
is included (`postman_collection.json`).

## Streamlit dashboard (optional)

```bash
pip install streamlit plotly requests
streamlit run streamlit_app.py
```

The API base URL can be changed from the sidebar (defaults to `API_BASE` or `http://localhost:8000/api/v1`).

## Tests

```bash
make test       # inside Docker, against a separate test_db
# or locally:
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/test_db pytest
```

66 tests cover the raw loader, staging normalisation, the dimensional model, the data quality checks,
the analytics endpoints and a full pipeline run on the sample CSV. The suite drops and recreates the
schema, so it refuses to run unless the database name contains `test`. CI also checks that the
migrations apply to an empty database and runs `ruff` (pyflakes rules only for now).

## Known limitations

The source data has gaps that limit some answers — for example, most segments have no usable status,
so network-status metrics are approximate, and the dataset is a single snapshot rather than a time
series. See [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) and
[docs/DATA_QUALITY_REPORT.md](docs/DATA_QUALITY_REPORT.md).

## Project layout

```
app/             FastAPI app: routers, models, schemas, health and data quality
etl/             raw loader, staging + marts transforms, SQL views, run_pipeline
alembic/         database migrations
tests/           pytest suite + sample CSV
docs/            results, limitations, data quality, API guide; docs/history/ = per-stage notes
scripts/dev/     ad-hoc scripts used while building each stage
streamlit_app.py optional dashboard
```

## License

Released under the [MIT License](LICENSE).
