# API REST ETAPA 4 - Guía de Consumo

## 🎯 Inicio Rápido

### URL Base
```
http://localhost:8000/api/v1
```

### Documentación Interactiva
```
Swagger: http://localhost:8000/api/v1/docs
ReDoc: http://localhost:8000/api/v1/redoc
```

---

## 📡 Ejemplos de Consumo

### 1. Pregunta 1: Desigualdad Territorial

#### Sin filtros
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial"
```

#### Con filtro por comuna
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?by_comuna_id=1"
```

#### Con paginación y ordenamiento
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?limit=5&offset=0&order_by=tasa_operatividad_pct&order_direction=desc"
```

#### Python
```python
import requests

response = requests.get(
    "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial",
    params={
        "limit": 10,
        "offset": 0,
        "order_by": "total_length_km",
        "order_direction": "desc"
    }
)

data = response.json()
for comuna in data["comunas"]:
    print(f"{comuna['comuna_name']}: {comuna['total_length_km']} km")
```

---

### 2. Pregunta 2: Barrios con Peor Acceso

#### Buscar barrio específico
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/2/barrios-peor-acceso?by_barrio_name=Versalles"
```

#### Filtrar por comuna
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/preguntas/2/barrios-peor-acceso?by_comuna_id=15&limit=20"
```

#### JavaScript/Node.js
```javascript
fetch('http://localhost:8000/api/v1/analytics/preguntas/2/barrios-peor-acceso?by_comuna_id=15')
  .then(res => res.json())
  .then(data => {
    console.log(`Barrios en comuna 15: ${data.cantidad_barrios}`);
    data.barrios.forEach(barrio => {
      console.log(`- ${barrio.barrio_name}: ${barrio.promedio_length_km} km promedio`);
    });
  });
```

---

### 3. Pregunta 10: Calles con Alta Densidad

#### Top 50 calles
```bash
curl "http://localhost:8000/api/v1/analytics/preguntas/10/calles-alta-densidad?limit=50"
```

#### Buscar calle específica
```bash
curl "http://localhost:8000/api/v1/analytics/preguntas/10/calles-alta-densidad?by_calle_nombre=Libertador&limit=5"
```

#### Con mínimo de segmentos
```bash
curl "http://localhost:8000/api/v1/analytics/preguntas/10/calles-alta-densidad?min_segmentos=10&limit=20"
```

#### JavaScript
```javascript
async function getTopStreets(minSegments = 0) {
  const params = new URLSearchParams({
    limit: 50,
    min_segmentos: minSegments,
    order_direction: 'desc'
  });
  
  const response = await fetch(
    `http://localhost:8000/api/v1/analytics/preguntas/10/calles-alta-densidad?${params}`
  );
  
  const data = await response.json();
  return data.top_calles;
}

// Uso
getTopStreets(5).then(calles => {
  calles.forEach(calle => {
    console.log(`${calle.calle_nombre}: ${calle.cantidad_segmentos} segmentos, ${calle.total_length_km} km`);
  });
});
```

---

### 4. Resumen Ejecutivo

#### CURL
```bash
curl "http://localhost:8000/api/v1/analytics/resumen"
```

#### Respuesta esperada
```json
{
  "total_segmentos": 8292,
  "total_km": 12974.58,
  "total_comunas": 15,
  "total_barrios": 46,
  "total_calles": 290,
  "segmentos_operacionales": 0,
  "tasa_operatividad_pct": 0.0
}
```

#### Python
```python
import requests
import json

response = requests.get("http://localhost:8000/api/v1/analytics/resumen")
data = response.json()

print(f"""
Red de Ciclovías CABA - Resumen Ejecutivo
==========================================
Total de segmentos: {data['total_segmentos']:,}
Extensión total: {data['total_km']:,.2f} km
Comunas cubiertas: {data['total_comunas']}
Barrios cubiertos: {data['total_barrios']}
Calles diferentes: {data['total_calles']}
Operatividad: {data['tasa_operatividad_pct']}%
""")
```

---

## 🔍 Parámetros Comunes

### Paginación

Disponible en la mayoría de endpoints:

```bash
# Límite de resultados (1-1000, default: 50)
?limit=20

# Desplazamiento (default: 0)
?offset=10

# Ejemplo: página 2 (20 items por página)
?limit=20&offset=20
```

### Ordenamiento

Disponible en endoints con listados:

```bash
# Campo por el que ordenar
?order_by=total_length_km

# Dirección (asc o desc, default: desc)
?order_direction=asc

# Ejemplo
?order_by=promedio_length_km&order_direction=asc
```

---

## 📊 Estructura de Respuestas

### Pregunta 1 - Desigualdad Territorial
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
    }
  ]
}
```

### Pregunta 2 - Barrios Peor Acceso
```json
{
  "cantidad_barrios": 46,
  "barrios": [
    {
      "barrio_id": 1,
      "barrio_name": "Versalles",
      "comuna_name": "Comuna 15",
      "total_segmentos": 21,
      "total_length_km": 32.34,
      "promedio_length_km": 1.54
    }
  ],
  "ordenamiento": "promedio_length_km ASC"
}
```

### Pregunta 10 - Calles Alta Densidad
```json
{
  "cantidad_calles": 50,
  "top_calles": [
    {
      "calle_nombre": "del libertador av.",
      "tipo_calle": "avenida",
      "cantidad_segmentos": 312,
      "total_length_km": 652.14,
      "promedio_length_km": 2.09
    }
  ],
  "criterio": "Calles con múltiples segmentos de ciclovía"
}
```

---

## 🔐 Manejo de Errores

Todos los errores retornan formato estándar:

```json
{
  "detail": "Error message"
}
```

### Códigos de Error

| Código | Significado |
|--------|------------|
| 200 | OK - Solicitud exitosa |
| 400 | Bad Request - Parámetros inválidos |
| 404 | Not Found - Recurso no existe |
| 500 | Server Error - Error interno |

### Ejemplos

```bash
# Parámetro inválido
curl "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?limit=2000"
# {"detail":"ensure this value is less than or equal to 1000"}

# Tipo incorrecto
curl "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?by_comuna_id=abc"
# {"detail":"value is not a valid integer"}
```

---

## 💻 Ejemplos por Lenguaje

### Python + Pandas

```python
import requests
import pandas as pd

# Obtener datos
response = requests.get("http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial")
data = response.json()

# Convertir a DataFrame
df = pd.DataFrame(data["comunas"])

# Análisis
print(df.head())
print(df.describe())
print(df.nlargest(5, "total_length_km")[["comuna_name", "total_length_km"]])
```

### JavaScript + Axios

```javascript
const axios = require('axios');

const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1'
});

// Obtener pregunta 1
api.get('/analytics/preguntas/1/desigualdad-territorial', {
  params: {
    limit: 10,
    order_by: 'total_length_km'
  }
}).then(response => {
  console.log(`Comunas analizadas: ${response.data.cantidad_comunas}`);
  response.data.comunas.forEach(c => {
    console.log(`${c.comuna_name}: ${c.total_length_km} km`);
  });
});
```

### Shell Script

```bash
#!/bin/bash

BASE_URL="http://localhost:8000/api/v1"

# Obtener resumen
echo "=== RESUMEN EJECUTIVO ==="
curl -s "$BASE_URL/analytics/resumen" | jq '.'

# Obtener top 5 comunas
echo -e "\n=== TOP 5 COMUNAS ==="
curl -s "$BASE_URL/analytics/preguntas/1/desigualdad-territorial?limit=5" | \
  jq '.comunas[] | "\(.comuna_name): \(.total_length_km) km"'

# Obtener barrios en comuna específica
echo -e "\n=== BARRIOS COMUNA 15 ==="
curl -s "$BASE_URL/analytics/preguntas/2/barrios-peor-acceso?by_comuna_id=15" | \
  jq '.barrios[] | "\(.barrio_name): \(.promedio_length_km) km promedio"'
```

### R

```r
# install.packages("httr")
library(httr)
library(jsonlite)

base_url <- "http://localhost:8000/api/v1"

# GET Pregunta 1
response <- GET(paste0(base_url, "/analytics/preguntas/1/desigualdad-territorial"))
data <- fromJSON(content(response, as = "text"))

# Convertir a data frame
df <- as.data.frame(do.call(rbind, data$comunas))

# Visualizar
head(df)
summary(df$total_length_km)
```

---

## 🧪 Testing & Validación

### Script de Testing Completo

```bash
#!/bin/bash

API="http://localhost:8000/api/v1"
PASS=0
FAIL=0

test_endpoint() {
  local name=$1
  local url=$2
  local expected_status=$3
  
  echo -n "Testing $name... "
  
  status=$(curl -s -o /dev/null -w "%{http_code}" "$url")
  
  if [ "$status" -eq "$expected_status" ]; then
    echo "PASS (${status})"
    ((PASS++))
  else
    echo "FAIL (expected ${expected_status}, got ${status})"
    ((FAIL++))
  fi
}

# Tests
test_endpoint "Health" "http://localhost:8000/health" 200
test_endpoint "API Root" "$API/" 200
test_endpoint "Pregunta 1" "$API/analytics/preguntas/1/desigualdad-territorial" 200
test_endpoint "Pregunta 2" "$API/analytics/preguntas/2/barrios-peor-acceso" 200
test_endpoint "Pregunta 10" "$API/analytics/preguntas/10/calles-alta-densidad" 200
test_endpoint "Resumen" "$API/analytics/resumen" 200

echo -e "\n=== RESULTADO ==="
echo "PASS: $PASS"
echo "FAIL: $FAIL"
```

---

## 🚀 Producción

### Health Check
```bash
curl -X GET "http://localhost:8000/health"
# {"status": "healthy"}
```

### Monitoreo Básico
```bash
# Response time
curl -w "Time: %{time_total}s\n" -o /dev/null \
  "http://localhost:8000/api/v1/analytics/resumen"

# Load test con ApacheBench
ab -n 1000 -c 10 http://localhost:8000/api/v1/analytics/resumen
```

---

## 📚 Referencias

- API Docs: `/api/v1/docs`
- OpenAPI JSON: `/api/v1/openapi.json`
- Código: `app/api/analytics_v2.py`
- Schemas: `app/schemas/api_responses.py`

---

**Version**: 1.0.0
**Last Updated**: 2025-01-22
**Status**: Production Ready ✓
