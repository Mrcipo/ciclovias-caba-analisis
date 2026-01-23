# 🚀 QUICK START - Reproducir en <30 Minutos

**Guía paso a paso para tener el proyecto funcionando completamente en menos de 30 minutos.**

---

## ⏱️ Timeline Estimado

| Paso | Tiempo | Acción |
|------|--------|--------|
| 1. Setup | 3 min | Git clone + Docker |
| 2. Iniciar | 2 min | docker compose up |
| 3. ETL | 5 min | Cargar datos |
| 4. Verificar | 2 min | Tests + health |
| 5. Explorar | 10 min | API + Swagger |
| 6. Demo | 5 min | Streamlit |
| **TOTAL** | **27 min** | ✅ End-to-end |

---

## 📋 Requisitos Previos

**Verificar que tienes:**

```bash
# Docker
docker --version
# Docker version 20.10+

# Docker Compose
docker compose version
# Docker Compose version 2.0+

# Git
git --version
# git version 2.30+

# Opcional: curl (para tests)
curl --version
```

**Si falta algo:**
- [Docker Desktop](https://www.docker.com/products/docker-desktop)
- [Git](https://git-scm.com/)

---

## 🎯 Paso 1: Clonar Repositorio (3 min)

### Opción A: Usar GitHub CLI
```bash
gh repo clone yourusername/ciclovias-caba-analisis
cd ciclovias-caba-analisis
```

### Opción B: Usar Git
```bash
git clone https://github.com/yourusername/ciclovias-caba-analisis.git
cd ciclovias-caba-analisis
```

### Opción C: Descargar ZIP
1. Ir a: https://github.com/yourusername/ciclovias-caba-analisis
2. Click "Code" → "Download ZIP"
3. Descomprimir
4. `cd ciclovias-caba-analisis`

✅ **Status**: Proyecto descargado

---

## 🐳 Paso 2: Iniciar Docker (2 min)

### Comando
```bash
docker compose up -d
```

### Qué esperar
```
Creating network "ciclovias-caba-analisis_default" with the default driver
Creating ciclovias-caba-analisis-db-1  ... done
Creating ciclovias-caba-analisis-app-1 ... done

✅ Servicios iniciados
```

### Verificar que está ejecutando
```bash
docker compose ps

# Debería mostrar:
# NAME                        STATUS
# ciclovias-caba-analisis-db-1   Up 2 seconds
# ciclovias-caba-analisis-app-1  Up 2 seconds
```

### Esperar inicialización
```bash
# Esperar 20 segundos para que PostgreSQL esté listo
sleep 20

# Verificar que DB está accesible
docker compose exec db pg_isready
# Output: accepting connections ✅
```

✅ **Status**: Docker ejecutando

---

## 📊 Paso 3: Ejecutar ETL (5 min)

### Cargar datos

```bash
# Option 1: Usar Makefile (recomendado)
make etl

# Option 2: Comando manual
docker compose exec -T app python -m etl.load_raw
docker compose exec -T app python -m etl.transform_marts
```

### Qué esperar
```
▶ Ejecutando ETL Pipeline...
  Step 1: Load raw data
  [████████████████████] 2,764 rows loaded ✅
  Step 2: Transform to marts
  [████████████████████] 8,292 rows created ✅
✓ ETL completado
```

### Esperar terminar
```
Tiempo estimado: 2-3 minutos
Indicador: Cuando aparece "✓ ETL completado"
```

✅ **Status**: Datos cargados

---

## ✅ Paso 4: Verificar Sistema (2 min)

### 4.1 Health Check
```bash
curl http://localhost:8000/health | jq .

# Esperado:
{
  "status": "healthy",
  "checks": {
    "database": {"status": "ok"},
    "data_freshness": {"status": "ok"},
    "data_completeness": {"status": "ok", "record_count": 8292},
    "etl_error_rate": {"status": "ok"}
  }
}
```

✅ **Si todo es "ok"**: Sistema funcionando

❌ **Si algo es "error"**: Ver troubleshooting abajo

### 4.2 Ejecutar Tests
```bash
# Option 1: Makefile
make test

# Option 2: Manual
docker compose exec -T app pytest tests/ -v

# Esperado:
# test_etl.py::TestCicloviasIngestion::test_normalize_column_names PASSED [6%]
# test_etl.py::TestMartsTransformer::test_init_dimensions PASSED [12%]
# ...
# ===== 41 passed in 15.23s =====
```

✅ **Status**: Tests pasando

---

## 🌐 Paso 5: Explorar API (10 min)

### 5.1 Acceder a Swagger UI
```
URL: http://localhost:8000/api/v1/docs
```

**En el navegador**:
1. Abre http://localhost:8000/api/v1/docs
2. Verás interfaz interactiva Swagger
3. Expande endpoints (▶) para ver detalles
4. Haz click en "Try it out" para ejecutar

### 5.2 Test: Resumen Ejecutivo
```bash
curl -s http://localhost:8000/api/v1/analytics/resumen | jq .

# Esperado:
{
  "total_segmentos": 8292,
  "total_km": 12974.58,
  "total_comunas": 15,
  "total_barrios": 46,
  "total_calles": 290
}
```

### 5.3 Test: Pregunta 1 (Desigualdad Territorial)
```bash
curl -s "http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?limit=3" | jq '.comunas[] | {name, total_length_km}'

# Esperado:
{
  "name": "Comuna 1",
  "total_length_km": 1705.43
}
{
  "name": "Comuna 2",
  "total_length_km": 1450.25
}
{
  "name": "Comuna 3",
  "total_length_km": 1980.12
}
```

### 5.4 Otras URLs Útiles
```
ReDoc (documentation):   http://localhost:8000/api/v1/redoc
OpenAPI schema:         http://localhost:8000/api/v1/openapi.json
Health check:           http://localhost:8000/health
Root endpoint:          http://localhost:8000/
```

✅ **Status**: API funcionando

---

## 🎬 Paso 6: Demo Interactiva (5 min)

### 6.1 Ver Demo ETAPA 5
```bash
# Option 1: Makefile
make demo

# Option 2: Manual
docker compose exec -T app python demo_etapa5.py
```

### Qué verás
```
╔═══════════════════════════════════════╗
║   DEMO ETAPA 5 - OBSERVABILIDAD      ║
╚═══════════════════════════════════════╝

▶ Demo: JSON Logging
  {"timestamp":"2025-01-22T15:30:45Z","level":"INFO",...}

▶ Demo: Pipeline Metrics
  Phase: load | Duration: 145ms | Rows: 2764

▶ Demo: Data Quality Checks
  Total checks: 7 | Critical: 0 | Warnings: 2

▶ Demo: Health Checks
  Status: healthy | All checks passed ✅

===== DEMO COMPLETADA =====
```

### 6.2 Streamlit Dashboard (Opcional)
```bash
# Instalar streamlit (si no lo tiene)
pip install streamlit

# Ejecutar demo
streamlit run streamlit_app.py

# Se abre automáticamente en:
# http://localhost:8501
```

✅ **Status**: Demo ejecutada

---

## 🎉 ¡LISTO! Verificación Final

```bash
# Checklist:
✅ Docker ejecutando (docker compose ps)
✅ DB accesible (health check = ok)
✅ Datos cargados (8,292 registros)
✅ Tests pasando (41 tests passed)
✅ API respondiendo (curl resumen = 200 OK)
✅ Demo ejecutada
```

**Tiempo total**: ~27 minutos ⏱️

---

## 🚀 Próximos Pasos

### Para Exploración
```bash
# 1. Acceder a Swagger
open http://localhost:8000/api/v1/docs

# 2. Ejecutar algunas queries
curl http://localhost:8000/api/v1/analytics/preguntas/2/barrios-peor-acceso | jq .

# 3. Ver logs en vivo
docker compose logs -f app | jq .
```

### Para Desarrollo
```bash
# 1. Entrar a container
docker compose exec app bash

# 2. Ver estructura proyecto
find app tests etl -type f -name "*.py" | head

# 3. Editar archivo
# (Cambios se reflejan automáticamente)
```

### Para Producción
```bash
# 1. Leer documentación de deployment
cat README.md | grep -A 20 "Deployment"

# 2. Configurar backups
# Ver: KNOWN_LIMITATIONS.md #14

# 3. Agregar autenticación
# Ver: KNOWN_LIMITATIONS.md #6
```

---

## ❌ Troubleshooting

### ❌ "Docker command not found"
```bash
# Solución: Instalar Docker Desktop
# https://www.docker.com/products/docker-desktop
```

### ❌ "docker compose: command not found"
```bash
# Solución: Actualizar Docker/Docker Compose
docker compose version
# Debe ser ≥ 2.0

# Si dice "docker-compose: command not found":
pip install docker-compose
```

### ❌ "Port 5432 already in use"
```bash
# Solución 1: Detener otro PostgreSQL
sudo systemctl stop postgresql

# Solución 2: Cambiar puerto en docker-compose.yml
# Editar: ports: - "5433:5432"

# Solución 3: Completar cleanup
docker compose down -v
docker compose up -d
```

### ❌ "Connection refused: localhost:8000"
```bash
# Problema: API aún no está lista

# Solución: Esperar más
sleep 30
curl http://localhost:8000/health

# Si sigue fallando:
docker compose logs app
# Buscar errores
```

### ❌ "ModuleNotFoundError: No module named 'etl'"
```bash
# Problema: Python no ve los módulos

# Solución: Entrar a container
docker compose exec app bash
cd /app
python -c "from etl.load_raw import main; main()"
```

### ❌ Tests fallan
```bash
# Ver detalles
docker compose exec app pytest tests/ -v --tb=long

# Si es por DB:
docker compose exec db psql -U postgres -c "SELECT 1"

# Re-crear DB
docker compose down -v
docker compose up -d
sleep 20
make etl
make test
```

### ✅ "Si todo falla: reset completo"
```bash
# Opción nuclear (borra todo)
docker compose down -v
rm -rf logs/
docker compose up -d
sleep 30
make etl
make test
make health
```

---

## 📚 Documentación Relacionada

- [README.md](README.md) - Overview y decisiones técnicas
- [RESULTADOS.md](RESULTADOS.md) - Detalle de 10 preguntas
- [API_CONSUMO_GUIA.md](API_CONSUMO_GUIA.md) - Ejemplos de consumo
- [ETAPA_5.md](ETAPA_5.md) - Observabilidad técnico
- [DATA_QUALITY_REPORT.md](DATA_QUALITY_REPORT.md) - Calidad de datos
- [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) - Limitaciones conocidas
- [Makefile](Makefile) - Comandos disponibles

---

## 💡 Tips & Tricks

### Ver logs en tiempo real (JSON formateado)
```bash
docker compose logs -f app | jq '.' 2>/dev/null
```

### Ejecutar query SQL directamente
```bash
docker compose exec db psql -U postgres -d ciclovias_caba_db -c "SELECT COUNT(*) FROM fact_segmento_ciclovias;"
```

### Rebuild si cambios no aparecen
```bash
docker compose down
docker compose build --no-cache
docker compose up -d
```

### Ver cuánto espacio ocupa
```bash
docker compose exec db du -sh /var/lib/postgresql/data
```

### Backup de DB antes de cambios grandes
```bash
docker compose exec db pg_dump -U postgres ciclovias_caba_db > backup_$(date +%Y%m%d).sql
```

---

## ✨ Ahora que tienes todo funcionando...

### Tareas Sugeridas

1. **Exploración de Datos** (15 min)
   - [ ] Accede a Swagger
   - [ ] Ejecuta todas las 10 preguntas
   - [ ] Nota cual es tu favorita

2. **Análisis Profundo** (30 min)
   - [ ] Compara comunas (Pregunta 1)
   - [ ] Identifica barrios críticos (Pregunta 2)
   - [ ] Lee DATA_QUALITY_REPORT.md

3. **Integración** (1 hora)
   - [ ] Haz script Python consumiendo API
   - [ ] Integra en Tableau/PowerBI
   - [ ] Crea dashboard personalizado

4. **Roadmap Futuro** (planificación)
   - [ ] Lee KNOWN_LIMITATIONS.md
   - [ ] Prioriza qué mejorar
   - [ ] Contacta a tu PM

---

## 🎓 Resumen Técnico

```
                         ┌──────────────┐
                         │  Streamlit   │
                         │  Dashboard   │
                         └──────┬───────┘
                                │ HTTP
                         ┌──────▼───────┐
                         │  FastAPI     │
                         │  /api/v1/*   │
                         └──────┬───────┘
                                │ SQLAlchemy
                         ┌──────▼───────┐
                         │ PostgreSQL   │
                         │ Star Schema  │
                         │ 8,292 rows   │
                         └──────────────┘
```

**Stack**:
- FastAPI 0.109+ (API)
- PostgreSQL 12+ (Data)
- SQLAlchemy 2.0+ (ORM)
- Pytest (Testing)
- Docker Compose (Deployment)

**Data**:
- 8,292 segmentos de ciclovía
- 15 comunas
- 46 barrios
- 290 calles
- 100% de completitud

**Endpoints**:
- 1 Resumen
- 10 Preguntas analíticas
- 1 Health check
- OpenAPI/Swagger auto-documentado

---

## 🎯 Meta del Quick Start

```
✅ Repositorio clonado
✅ Docker ejecutando
✅ Datos cargados
✅ Tests pasando
✅ API respondiendo
✅ Demo ejecutada
✅ Listo para explorarlo
✅ Tiempo: <30 minutos
✅ Reproducible por terceros
```

---

**¿Necesitas ayuda?**

1. Revisa [Troubleshooting](#-troubleshooting) arriba
2. Lee [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md)
3. Abre Issue en GitHub
4. Contacta al equipo

---

**Quick Start Version**: 1.0
**Última Actualización**: 22 de Enero de 2025
**Tiempo Estimado**: 27 minutos ⏱️
