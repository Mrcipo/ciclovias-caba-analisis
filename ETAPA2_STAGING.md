# ETAPA 2 — Staging (Normalización)

## Resumen Ejecutivo

ETAPA 2 implementa la **transformación de raw → staging** con normalización, validación y generación de flags de calidad. Los datos pasan por:

1. **Normalización de strings**: trim, lowercase, manejo de espacios
2. **Coerción de tipos**: conversión segura a float (extensiones)
3. **Validación de categorías**: mapeo contra catálogo versionado
4. **Generación de flags de calidad**: detección de anomalías (extensiones negativas, nulos críticos, etc.)
5. **Reportes de calidad**: análisis de validez y warnings

## Componentes Implementados

### 1. Modelos (Models)

#### `CategoryCatalog`
Tabla que mantiene un catálogo versionado de categorías.

**Campos:**
- `category_type`: tipo de categoría (ej: "estado", "tipo")
- `category_value`: valor original (ej: "en construcción")
- `normalized_value`: valor normalizado (ej: "en_construccion")
- `version`: número de versión (para auditoría)
- `is_active`: flag de vigencia
- `notes`: notas de negocio

**Ejemplo de datos:**
```
estado | operativa | operativa | v1 | activo
estado | en construcción | en_construccion | v1 | activo
tipo | ciclopista | ciclopista | v1 | activo
```

#### `StagingCiclovias`
Tabla de datos transformados y validados.

**Campos normalizados:**
- `tipo_normalized`: tipo normalizado
- `nombre_normalized`: nombre normalizado
- `estado_normalized`: estado normalizado
- `extension_km_numeric`: extensión coercionada a float
- `comuna_code`: código de comuna
- `barrio_normalized`: barrio normalizado

**Campos de calidad:**
- `quality_flags`: dict con flags de anomalías
  - `negative_extension`: extensión negativa
  - `unrealistic_extension`: extensión >500km
  - `missing_nombre`: falta nombre (crítico)
  - etc.
- `validation_warnings`: lista de advertencias de transformación
- `is_valid`: bool (True si pasa validaciones críticas)

### 2. Transformador (`StagingTransformer`)

Clase que ejecuta la transformación row-by-row.

**Métodos principales:**

```python
# Normalización
normalize_string(value) → str | None
  # Trim, lowercase, manejo de nulos

# Coerción
coerce_to_float(value) → float | None
  # Convierte "10,5" o "10.5" a 10.5

# Categorías
normalize_category(value, category_type) 
  → (normalized_value, warning_if_any)
  # Busca en catálogo, retorna warning si no encontrada

# Validaciones
validate_extension(ext_numeric) → dict | None
  # Detecta valores negativos, poco realistas

# Transformación completa
transform_row(raw_record, run_id) → StagingCiclovias
  # Ejecuta todo el pipeline de un registro

transform_run(run_id) → dict
  # Transforma todos los raw records de una corrida
```

### 3. Endpoints API

#### POST `/api/v1/etl/staging/transform/{run_id}`
Ejecuta la transformación de una corrida.

**Respuesta:**
```json
{
  "run_id": "run_20250121_120000_abc123",
  "status": "success",
  "message": "Transformación completada: 150 filas",
  "rows_processed": 150,
  "rows_inserted": 150,
  "rows_failed": 0
}
```

#### GET `/api/v1/etl/staging?limit=100&only_valid=false`
Obtiene registros de staging.

**Parámetros:**
- `limit`: cantidad de registros (default 100)
- `only_valid`: si True, solo válidos (default False)

**Respuesta:**
```json
[
  {
    "id": 1,
    "raw_id": 1,
    "run_id": "run_...",
    "nombre_normalized": "ciclovía 1",
    "tipo_normalized": "ciclopista",
    "estado_normalized": "operativa",
    "extension_km_numeric": 10.5,
    "is_valid": true,
    "quality_flags": null,
    "validation_warnings": null,
    "transformed_at": "2025-01-21T12:00:00"
  }
]
```

#### GET `/api/v1/etl/staging/quality-report/{run_id}`
Genera reporte de calidad de datos.

**Respuesta:**
```json
{
  "run_id": "run_...",
  "total_records": 150,
  "valid_records": 145,
  "invalid_records": 5,
  "validity_rate": 96.67,
  "top_quality_flags": [
    ["unrealistic_extension", 3],
    ["missing_nombre", 2]
  ],
  "top_warnings": [
    ["Could not coerce extension_km", 5],
    ["Category 'unknown' not found in catalog", 2]
  ]
}
```

### 4. Catálogo Inicializado

Se inicializa automáticamente con `init_catalog.py`:

**Estados:**
- `operativa` → operativa
- `en construcción` → en_construccion
- `planificada` → planificada
- `proyectada` → proyectada

**Tipos:**
- `ciclopista` → ciclopista
- `ciclocarril` → ciclocarril
- `senda` → senda

### 5. Tests (18 tests)

Cobertura completa:
- ✓ Normalización de strings (trim, case, nulos)
- ✓ Coerción de tipos (float, valores inválidos)
- ✓ Normalización de categorías (lookup, case-insensitive, not found)
- ✓ Validaciones de calidad (extensiones negativas, poco realistas)
- ✓ Transformación de filas (válidas, inválidas, missing críticos)
- ✓ Transformación de corridas completas

**Ejecutar:**
```bash
docker compose exec app pytest tests/test_staging.py -v
```

## Flujo E2E (ETAPA 0 → ETAPA 1 → ETAPA 2)

### 1. Ingestar (ETAPA 1)
```bash
curl -X POST "http://localhost:8000/api/v1/etl/ingest/ciclovias" \
  -F "file=@data/ciclovias.csv" \
  -F "dataset_version=v1.0"
```

Response:
```json
{
  "run_id": "run_20250121_120000_abc123",
  "status": "success",
  "rows_processed": 150,
  "rows_inserted": 150,
  "rows_failed": 0
}
```

### 2. Transformar a Staging (ETAPA 2)
```bash
curl -X POST "http://localhost:8000/api/v1/etl/staging/transform/run_20250121_120000_abc123"
```

Response:
```json
{
  "run_id": "run_20250121_120000_abc123",
  "status": "success",
  "rows_processed": 150,
  "rows_inserted": 150,
  "rows_failed": 0
}
```

### 3. Obtener datos transformados
```bash
curl "http://localhost:8000/api/v1/etl/staging?limit=5"
```

### 4. Reporte de calidad
```bash
curl "http://localhost:8000/api/v1/etl/staging/quality-report/run_20250121_120000_abc123"
```

## Migraciones Alembic

Se generó automáticamente:
```
alembic/versions/3bc7474c72c9_add_staging_tables_and_category_catalog.py
```

Contiene:
- Tabla `category_catalog`
- Tabla `stg_ciclovias`

Aplicada con:
```bash
docker compose exec app alembic upgrade head
```

## Próximas Etapas

- **ETAPA 3**: Analytic (marts) — crear vistas/tablas de hechos y dimensiones
- **ETAPA 4**: Métricas — cálculo de 10 preguntas de negocio
- **ETAPA 5**: Visualización — dashboard/Streamlit
- **ETAPA 6**: Documentación — README final + architecture diagrams

## Criterios de Aceptación (ETAPA 2)

✅ `stg_ciclovias` con tipos correctos + flags + warnings
✅ Catálogo de categorías versionado (11 categorías inicializadas)
✅ Normalización de strings (trim, case)
✅ Coerción de tipos (extensión a float)
✅ Validación de categorías contra catálogo
✅ Generación de flags de calidad (nulos, valores negativos/poco realistas)
✅ Reportes de validez y warnings
✅ 18 tests pasando
✅ Endpoints API funcionales
✅ Migraciones Alembic aplicadas

## Línea de Comandos Útiles

```bash
# Inicializar catálogo
docker compose exec app python -m etl.init_catalog

# Ejecutar tests
docker compose exec app pytest tests/test_staging.py -v

# Ejemplo E2E
docker compose exec app python examples/etapa2_staging_example.py

# Consultar datos en staging
docker compose exec db psql -U postgres -d ciclovias_caba_db -c \
  "SELECT id, nombre_normalized, tipo_normalized, is_valid FROM stg_ciclovias LIMIT 10;"

# Reporte de calidad en DB
docker compose exec db psql -U postgres -d ciclovias_caba_db -c \
  "SELECT COUNT(*), is_valid FROM stg_ciclovias GROUP BY is_valid;"
```
