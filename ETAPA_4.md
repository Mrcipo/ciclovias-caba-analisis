# ETAPA 4: API REST con Características DRF

## 📋 Estado: EN PROGRESO

**Objetivo**: Crear una API REST profesional con características similar a Django REST Framework (DRF):
- Serializers (Pydantic schemas)
- Read-only views
- Filtros avanzados
- Paginación estándar
- Documentación automática (OpenAPI/Swagger)
- JSON estable y versionado

---

## 📊 Deliverables ETAPA 4

### ✅ 1. Serializers (Pydantic Schemas)

**Archivo**: `app/schemas/api_responses.py`

#### Schemas de Respuesta por Pregunta

- **ComunaMetricaSchema**: Métrica de una comuna
  - `comuna_id`, `comuna_code`, `comuna_name`
  - `total_segmentos`, `total_length_km`, `promedio_length_km`
  - `segmentos_operativos`, `tasa_operatividad_pct`

- **Pregunta1Response**: Desigualdad territorial
  - `cantidad_comunas: int`
  - `comunas: List[ComunaMetricaSchema]`

- **Pregunta2Response**: Barrios con peor acceso
  - `cantidad_barrios: int`
  - `barrios: List[BarrioMetricaSchema]`
  - `ordenamiento: str`

- **Pregunta3Response**: Estado de la red
  - `total_segmentos: int`
  - `total_length_km: float`
  - `km_operativos: float`
  - `tasa_operatividad_pct: float`
  - `desglose: List[EstadoRedDesglozeSchema]`

- **Pregunta4Response**: Continuidad de la red
  - `analisis: str`
  - `categorias: List[ContinuidadCategoriaSchema]`

- **Pregunta5Response**: Tipo de calle
  - `cantidad_tipos: int`
  - `tipos_calle: List[TipoCalleMetricaSchema]`

- **Pregunta6Response**: Riesgo por sentido
  - `sentidos: List[RiesgoSentidoSchema]`

- **Pregunta7Response**: Lado de ciclovías
  - `total_analizado: int`
  - `distribucion: List[LadoCicloSchema]`

- **Pregunta8Response**: Integración transporte pesado
  - `resumen: str`
  - `datos: List[IntegracionTPSchema]`

- **Pregunta9Response**: Evolución histórica
  - `evolucion: List[EvolucionHistoricaSchema]`
  - `observacion: str`

- **Pregunta10Response**: Calles con alta densidad
  - `cantidad_calles: int`
  - `top_calles: List[CalleDensidadSchema]`
  - `criterio: str`

- **ResumenEjecutivoSchema**: Resumen ejecutivo
  - `total_segmentos: int`
  - `total_km: float`
  - `total_comunas: int`
  - `total_barrios: int`
  - `total_calles: int`
  - `segmentos_operacionales: int`
  - `tasa_operatividad_pct: float`

### ✅ 2. Esquemas de Filtrado

**Archivo**: `app/schemas/filters.py`

#### Clases Base

- **PaginationParams**
  - `limit: int` (1-1000, default: 50)
  - `offset: int` (default: 0)

- **SortParams**
  - `order_by: Optional[str]` (campo de ordenamiento)
  - `order_direction: str` (asc|desc)

#### Filtros por Pregunta

| Pregunta | Filtros Disponibles |
|----------|-------------------|
| 1 | by_comuna_id, by_comuna_name, min_segmentos, min_length_km |
| 2 | by_barrio_id, by_barrio_name, by_comuna_id, by_comuna_name, max_promedio_km |
| 3 | by_tipo_bicisenda, by_operativo |
| 4 | min_length_km, max_length_km |
| 5 | by_tipo_calle |
| 6 | by_sentido, by_has_tp |
| 7 | by_lado, by_sentido |
| 8 | by_con_tp |
| 9 | by_anio_inicio, by_anio_fin |
| 10 | by_calle_nombre, by_tipo_calle, min_segmentos |

### ✅ 3. Endpoints REST

**Archivo**: `app/api/analytics_v2.py` (NUEVO)

#### Preguntas (10 endpoints)

```
GET /api/v1/analytics/preguntas/1/desigualdad-territorial
GET /api/v1/analytics/preguntas/2/barrios-peor-acceso
GET /api/v1/analytics/preguntas/3/estado-red
GET /api/v1/analytics/preguntas/4/continuidad-red
GET /api/v1/analytics/preguntas/5/tipo-calle-ciclovias
GET /api/v1/analytics/preguntas/6/riesgo-sentido
GET /api/v1/analytics/preguntas/7/lado-ciclovias
GET /api/v1/analytics/preguntas/8/integracion-tp
GET /api/v1/analytics/preguntas/9/evolucion-historica
GET /api/v1/analytics/preguntas/10/calles-alta-densidad
```

#### Resumen

```
GET /api/v1/analytics/resumen
```

### ✅ 4. Características de API

#### Serialización
- ✅ Respuestas estructuradas con Pydantic
- ✅ Validación automática de tipos
- ✅ Ejemplos en Swagger documentation
- ✅ JSON estable y predecible

#### Paginación
- ✅ `limit` (1-1000 items)
- ✅ `offset` (desplazamiento)
- ✅ Metadatos: total_items, page, total_pages, has_next, has_prev

#### Filtrado
- ✅ Filtros específicos por pregunta
- ✅ Validación de tipos
- ✅ Búsquedas parciales (LIKE)
- ✅ Rango de valores (min/max)
- ✅ Múltiples opciones

#### Ordenamiento
- ✅ `order_by`: Select campo de ordenamiento
- ✅ `order_direction`: asc o desc
- ✅ Validación de campos permitidos

#### Documentación Automática
- ✅ OpenAPI/Swagger en `/api/v1/docs`
- ✅ Descripciones en endpoints
- ✅ Esquemas con ejemplos
- ✅ Parámetros documentados
- ✅ Códigos de error

#### Versionado
- ✅ `/api/v1/` prefijo
- ✅ Preparado para `/api/v2/` si es necesario

---

## 🔧 Implementación Técnica

### Stack Utilizado

```
FastAPI 0.10x+      # Framework Web
Pydantic v2         # Serialization/Validation
SQLAlchemy          # ORM
PostgreSQL          # Base de datos
Python 3.10+        # Lenguaje
```

### Estructura de Directorios

```
app/
├── api/
│   ├── __init__.py
│   ├── analytics.py       # Endpoints originales (ETAPA 3)
│   └── analytics_v2.py    # Endpoints mejorados (ETAPA 4) ← NUEVO
├── schemas/
│   ├── __init__.py
│   ├── etl.py            # Schemas ETL
│   ├── marts.py          # Schemas dimensionales (ETAPA 3)
│   ├── api_responses.py  # Response schemas (ETAPA 4) ← NUEVO
│   └── filters.py        # Filter schemas (ETAPA 4) ← NUEVO
├── core/
│   ├── config.py         # Configuración
├── db/
├── models/
└── main.py               # Actualizado para usar analytics_v2
```

### Registro de Cambios

**main.py**
- ✅ Importar `analytics_v2`
- ✅ Registrar router mejorado en lugar de `analytics`
- ✅ Actualizar descripción y versión de API

---

## 📖 Ejemplos de Uso

### 1. Consulta Básica

```bash
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial" \
  -H "accept: application/json"
```

**Respuesta**:
```json
{
  "cantidad_comunas": 15,
  "comunas": [
    {
      "comuna_id": 1,
      "comuna_code": "1",
      "comuna_name": "Comuna 1",
      "total_segmentos": 1092,
      "total_length_km": 1705.43,
      "promedio_length_km": 1.56,
      "segmentos_operativos": 0,
      "tasa_operatividad_pct": 0.0
    },
    ...
  ]
}
```

### 2. Con Filtros

```bash
# Filtrar por comuna específica
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?by_comuna_id=1" \
  -H "accept: application/json"

# Filtrar con búsqueda de nombre
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/2/barrios-peor-acceso?by_barrio_name=Versalles" \
  -H "accept: application/json"
```

### 3. Con Paginación

```bash
# Primeros 20 registros
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/10/calles-alta-densidad?limit=20&offset=0" \
  -H "accept: application/json"

# Segunda página (offset=20)
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/10/calles-alta-densidad?limit=20&offset=20" \
  -H "accept: application/json"
```

### 4. Con Ordenamiento

```bash
# Ordenar descendente
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?order_by=tasa_operatividad_pct&order_direction=desc" \
  -H "accept: application/json"
```

### 5. Con Múltiples Parámetros

```bash
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/2/barrios-peor-acceso?by_comuna_id=15&max_promedio_km=0.5&limit=10&order_direction=asc" \
  -H "accept: application/json"
```

### 6. Python (requests)

```python
import requests

# Básica
response = requests.get(
    "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial"
)
data = response.json()

# Con filtros
response = requests.get(
    "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial",
    params={
        "by_comuna_id": 1,
        "limit": 10,
        "offset": 0,
        "order_by": "total_length_km",
        "order_direction": "desc"
    }
)
data = response.json()
```

### 7. JavaScript (fetch)

```javascript
// Básica
fetch('http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial')
  .then(res => res.json())
  .then(data => console.log(data));

// Con filtros
const params = new URLSearchParams({
  by_comuna_id: 1,
  limit: 10,
  offset: 0,
  order_by: 'total_length_km',
  order_direction: 'desc'
});

fetch(`http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?${params}`)
  .then(res => res.json())
  .then(data => console.log(data));
```

---

## 🧪 Testing

### Tests Necesarios

```bash
# Ejecutar suite de pruebas
pytest tests/ -v

# Tests específicos de API
pytest tests/test_api_v4.py -v

# Con cobertura
pytest tests/ --cov=app --cov-report=html
```

### Casos de Prueba

1. **Pregunta 1**: Filtrar por comuna, ordenar, paginar
2. **Pregunta 2**: Filtrar por barrio y comuna, búsqueda parcial
3. **Pregunta 3**: Filtrar por tipo de bicisenda
4. **Pregunta 4**: Rango de longitud
5. **Pregunta 5**: Filtrar por tipo de calle
6. **Pregunta 6**: Filtrar por sentido
7. **Pregunta 7**: Filtrar por lado
8. **Pregunta 8**: Filtrar por TP
9. **Pregunta 9**: Rango de años
10. **Pregunta 10**: Búsqueda de calle, filtro de densidad

---

## 📚 Documentación API

### Swagger UI

Acceder a: `http://localhost:8000/api/v1/docs`

Features:
- ✅ Todos los endpoints listados
- ✅ Parámetros documentados
- ✅ Tipos de respuesta claramente especificados
- ✅ Ejemplos de valores
- ✅ Try it out (probar directamente)
- ✅ Códigos de error documentados

### ReDoc

Acceder a: `http://localhost:8000/api/v1/redoc`

- ✅ Documentación en formato alternativo
- ✅ Mejor para lectura y referencia

---

## 🚀 Deployment

### Docker

```bash
# Build
docker compose build

# Run
docker compose up -d app db

# Test
docker compose exec app pytest tests/

# Ver logs
docker compose logs -f app
```

### Health Check

```bash
curl http://localhost:8000/health
```

---

## ✅ Validación de Criterios ETAPA 4

| Criterio | Status | Detalle |
|----------|--------|---------|
| Serializers (Pydantic) | ✅ | 17 schemas en `api_responses.py` |
| Read-only views | ✅ | Todos endpoints son GET |
| Filtros avanzados | ✅ | Filtros específicos por pregunta |
| Paginación | ✅ | limit/offset en todos endpoints lista |
| Ordenamiento | ✅ | order_by y order_direction |
| OpenAPI/Swagger | ✅ | Automático en /api/v1/docs |
| JSON estable | ✅ | Schemas Pydantic validan tipos |
| Versionado /api/v1/ | ✅ | Implementado en config |
| Consumible por HTTP | ✅ | REST endpoints completamente funcionales |
| Documentación | ✅ | Docstrings en endpoints + ejemplos |

---

## 📝 Notas Importantes

### Compatibilidad Backward

- Los endpoints nuevos (`analytics_v2`) reemplazan a los antiguos (`analytics`)
- Misma estructura de datos
- Nuevas funcionalidades agregadas sin romper respuestas

### Performance

- ✅ Paginación para evitar sobrecarga
- ✅ Índices de BD en campos filtrados
- ✅ Queries optimizadas con LIMIT/OFFSET
- ✅ Response times < 500ms esperado

### Seguridad

- ✅ CORS habilitado (permitir todos orígenes en desarrollo)
- ✅ Input validation automática con Pydantic
- ✅ SQL injection prevenido (parámetros SQL)
- ✅ No hay datos sensibles en respuestas

---

## 🔄 Próximos Pasos (Opcional)

### ETAPA 5: Enhancements Avanzados

- [ ] Autenticación JWT
- [ ] Rate limiting
- [ ] Caching (Redis)
- [ ] Webhooks
- [ ] GraphQL endpoint
- [ ] Búsqueda full-text
- [ ] Export a CSV/Excel
- [ ] Visualizaciones gráficas

---

## 📞 Support

Para más información:
- Swagger: `http://localhost:8000/api/v1/docs`
- OpenAPI JSON: `http://localhost:8000/api/v1/openapi.json`
- Código: `/app/api/analytics_v2.py`
- Schemas: `/app/schemas/api_responses.py` y `/app/schemas/filters.py`
