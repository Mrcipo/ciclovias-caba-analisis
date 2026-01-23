# Ciclovias CABA - Analisis de Infraestructura Ciclista

Plataforma de analisis geoespacial para ciclovias en CABA. Expone 10 preguntas clave via API REST y un dashboard opcional en Streamlit.

## Por que / Que / Como

- Por que: la infraestructura ciclista es heterogenea y requiere medicion comparable para decisiones de politica publica.
- Que: pipeline ETL + API + observabilidad que responde 10 preguntas de negocio y valida calidad de datos.
- Como: FastAPI + PostgreSQL + Docker + Pytest, con schemas Pydantic y salud del sistema.

## Arquitectura

```
Datos (CSV) --> ETL (load_raw -> transform_marts) --> PostgreSQL
                                            |--> API FastAPI (/api/v1)
                                            |--> Observabilidad (health, logs, DQ)
                                            |--> Streamlit
```

## Quick start (end-to-end < 30 min)

## Requisitos

- Docker + Docker Compose
- make
- jq (para ejemplos con salida JSON)
- Python 3.11+ (solo si usas Streamlit)

```bash
# 1) Configuracion
cp .env.example .env

# 2) Levantar servicios
make up

# 3) Correr ETL
make etl

# 4) Verificar salud
curl http://localhost:8000/health | jq .

# 5) Explorar API
Abrir en el navegador: http://localhost:8000/api/v1/docs
```

## Runbook (ejecucion)

- Con Makefile:
  ```bash
  make up
  make etl
  make test
  make health
  make streamlit   # opcional
  make down
  ```

- Con helper:
  ```bash
  python manage.py etl_run
  ```

- Manual (equivalente):
  ```bash
  docker compose up -d
  docker compose exec app python -m etl.load_raw
  docker compose exec app python -m etl.transform_marts
  docker compose exec app pytest tests/ -v
  curl http://localhost:8000/health | jq .
  ```

## API

Base URL: `http://localhost:8000/api/v1`

### Endpoints principales

- `GET /analytics/resumen`
- `GET /analytics/preguntas/1/desigualdad-territorial`
- `GET /analytics/preguntas/2/barrios-peor-acceso`
- `GET /analytics/preguntas/3/estado-red`
- `GET /analytics/preguntas/4/continuidad-red`
- `GET /analytics/preguntas/5/tipo-calle-ciclovias`
- `GET /analytics/preguntas/6/riesgo-sentido`
- `GET /analytics/preguntas/7/lado-ciclovias`
- `GET /analytics/preguntas/8/integracion-tp`
- `GET /analytics/preguntas/9/evolucion-historica`
- `GET /analytics/preguntas/10/calles-alta-densidad`

Ver detalle de metricas por pregunta en `RESULTADOS.md`.

### Ejemplos curl

```bash
# Resumen
curl -s http://localhost:8000/api/v1/analytics/resumen | jq .

# Pregunta 1 (top 3 comunas)
curl -s "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?limit=3" | jq .

# Pregunta 5 (tipos de calle)
curl -s "http://localhost:8000/api/v1/analytics/preguntas/5/tipo-calle-ciclovias" | jq .
```

### Ejemplo Python

```python
import requests

resumen = requests.get("http://localhost:8000/api/v1/analytics/resumen").json()
print(resumen["total_segmentos"], resumen["total_km"])
```

## Resultados (10 preguntas -> metrica -> endpoint)

Ver `RESULTADOS.md` para la tabla consolidada.

## Streamlit (opcional)

```bash
pip install streamlit
streamlit run streamlit_app.py
```

El dashboard permite configurar el `API Base URL` desde la sidebar.

## Decisiones tecnicas (resumen)

- FastAPI: tipado + OpenAPI automatico.
- PostgreSQL: base relacional solida para analisis.
- Pydantic: validacion de inputs/outputs.
- Docker: reproducibilidad y setup rapido.
- Pytest: pruebas automatizadas.

## Data Quality y Limitaciones

- Reporte de calidad: `DATA_QUALITY_REPORT.md`
- Limitaciones: `KNOWN_LIMITATIONS.md`

## Postman

Importar `postman_collection.json` y setear `Base URL = http://localhost:8000/api/v1`.

## Seguridad y datos sensibles

- No commitear `.env` (usar `.env.example`).
- Las credenciales en `docker-compose.yml` se leen desde variables de entorno.

## Documentacion adicional

- `QUICK_START.md` - guia paso a paso
- `API_CONSUMO_GUIA.md` - mas ejemplos
- `DOCUMENTATION_INDEX.md` - indice general

---

Version: 1.0.0
Ultima actualizacion: 2026-01-23
