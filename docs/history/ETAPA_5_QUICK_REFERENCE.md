# ETAPA 5 — Quick Reference

## 🚀 Inicio Rápido

### Instalar dependencias
```bash
poetry install
# o
pip install python-json-logger==2.0.7
```

### Ejecutar tests
```bash
# Todos
pytest tests/ -v

# Por módulo
pytest tests/test_etl.py -v
pytest tests/test_api_etapa5.py -v
pytest tests/test_data_quality.py -v

# Con cobertura
pytest tests/ --cov=app --cov-report=html
```

### Ver logs
```bash
# En tiempo real
tail -f logs/app.log

# Últimas 50 líneas
tail -50 logs/app.log

# Con jq (JSON pretty)
tail -f logs/app.log | jq .
```

### Health check
```bash
# Simple
curl http://localhost:8000/health

# Con jq
curl -s http://localhost:8000/health | jq .

# Watch cada 5 segundos
watch -n 5 'curl -s http://localhost:8000/health | jq ".status"'
```

### Demo
```bash
python demo_etapa5.py
```

---

## 📝 Logging

### Configurar en tu código
```python
from app.observability import configure_logging, ContextualLogger

# Setup inicial (una vez)
configure_logging(log_level="DEBUG", include_file_handler=True)

# Crear logger
logger = ContextualLogger(__name__)

# Usar con contexto
logger.set_context(run_id="run_20250122_001", stage="load")
logger.info("Iniciando carga", filename="data.csv", rows=1000)
logger.warning("Algo raro pasó", affected_rows=5)
logger.error("Fallo crítico", error_code="NULL_FIELD")
```

### Output (JSON, una línea por log)
```json
{"timestamp":"2025-01-22T15:30:00Z","level":"INFO","module":"__main__","function":"main","line":8,"message":"Iniciando carga","context":{"run_id":"run_20250122_001","stage":"load","filename":"data.csv","rows":1000}}
```

---

## 📊 Métricas

### Usar en ETL
```python
from app.observability import get_monitor

monitor = get_monitor(run_id="run_20250122_001")

# Fase 1
monitor.start_phase("load")
# ... do work ...
monitor.record_rows("load", processed=2764, inserted=2750, failed=14)
monitor.end_phase("load", "success")

# Fase 2
monitor.start_phase("transform")
# ... do work ...
monitor.end_phase("transform", "success")

# Reporte
report = monitor.get_report()
# {
#   "run_id": "...",
#   "phases": {"load": {...}, "transform": {...}},
#   "metrics": {...}
# }
```

---

## 🔍 Data Quality

### Ejecutar checks
```python
from app.observability import validate_data_quality
from app.db.base import SessionLocal

db = SessionLocal()
result = validate_data_quality(db)

print(f"Status: {result['status']}")
print(f"Critical: {result['critical']}")
print(f"Warning: {result['warning']}")

if result["critical"] > 0:
    for issue in result["issues"]:
        if issue["severity"] == "critical":
            print(f"❌ {issue['message']}")
```

### Checks disponibles
1. `null_critical_fields` - Nulls en length_km, calle_id
2. `value_ranges` - Valores en rango válido
3. `referential_integrity` - FKs válidas
4. `duplicates` - Múltiples hechos por staging_id
5. `dimension_coverage` - Cobertura > 95%
6. `new_categories` - Tipos inesperados
7. `data_freshness` - Datos no > 7 días

---

## 🏥 Health Checks

### Endpoint
```bash
curl http://localhost:8000/health | jq .
```

### Response Structure
```json
{
  "status": "healthy|degraded|unhealthy",
  "checks": {
    "database": {"status": "ok|degraded|error"},
    "data_freshness": {"status": "ok", "last_run": "..."},
    "data_completeness": {"status": "ok", "record_count": 8292},
    "etl_error_rate": {"status": "ok", "failure_rate": 0.0}
  },
  "alerts": [
    {
      "id": "alert_id",
      "name": "Alert Name",
      "severity": "critical|warning|info",
      "message": "...",
      "timestamp": "..."
    }
  ],
  "summary": {
    "total_checks": 4,
    "passed_checks": 4,
    "total_alerts": 0,
    "critical_alerts": 0,
    "warning_alerts": 0
  }
}
```

### Condiciones para alertas
- **CRITICAL**: Detiene procesamiento (DB down, nulls críticos)
- **WARNING**: Requiere atención (last run failed, stale data)
- **INFO**: Informacional (new types, first run)

---

## 📋 Tests

### Estructura
```
tests/
├── test_etl.py              (14 tests)
│   ├── TestCicloviasIngestion (3)
│   ├── TestMartsTransformer (4)
│   ├── TestDataIntegrity (2)
│   └── TestSchemaChanges (3)
├── test_api_etapa5.py       (14 tests)
│   ├── TestAPIHealth (2)
│   ├── TestAnalyticsEndpoints (6)
│   ├── TestResponseSchema (2)
│   ├── TestDataConsistency (2)
│   └── TestErrorHandling (2)
└── test_data_quality.py     (13 tests)
    ├── TestNullCriticalFields (2)
    ├── TestValueRanges (2)
    ├── TestReferentialIntegrity (1)
    ├── TestDuplicates (2)
    ├── TestDimensionCoverage (1)
    ├── TestNewCategories (1)
    ├── TestCompleteRunAllChecks (3)
    └── TestDataQualityIntegration (1)
```

### Ejecutar específicos
```bash
# Un test exacto
pytest tests/test_etl.py::TestCicloviasIngestion::test_create_etl_run -v

# Una clase
pytest tests/test_etl.py::TestCicloviasIngestion -v

# Con output
pytest tests/ -v -s

# Stopear en primer fallo
pytest tests/ -x

# Solo fallos
pytest tests/ --lf

# Último ejecución + fallidos
pytest tests/ --ff
```

---

## 🗄️ Auditoría

### Tabla: etl_runs
```sql
SELECT 
  run_id, 
  status, 
  rows_processed, 
  rows_inserted, 
  rows_failed,
  started_at,
  finished_at
FROM etl_runs
ORDER BY started_at DESC
LIMIT 10;
```

### Tabla: dq_issues (sugerida)
```sql
CREATE TABLE dq_issues (
  id SERIAL PRIMARY KEY,
  run_id VARCHAR(50),
  check_name VARCHAR(100),
  severity VARCHAR(20),
  message TEXT,
  affected_rows INTEGER,
  details JSONB,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  resolved BOOLEAN DEFAULT FALSE,
  FOREIGN KEY (run_id) REFERENCES etl_runs(run_id)
);
```

---

## 🔗 Módulos Observability

### Imports disponibles
```python
from app.observability import (
    configure_logging,           # Configurar logging JSON
    ContextualLogger,            # Logger con contexto
    logger,                      # Logger global
    MetricsCollector,            # Colector de métricas
    PipelineMonitor,             # Monitor de fases
    get_monitor,                 # Get/create monitor global
    DataQualityChecker,          # Verificador DQ
    DataQualityIssue,            # Issue dataclass
    SeverityLevel,               # Enum de severidad
    validate_data_quality,       # Helper para DQ checks
)

from app.health import (
    HealthChecker,               # Verificador de salud
    HealthStatus,                # Enum de status
    Alert,                       # Alert dataclass
    AlertSeverity,               # Enum de severidad
    get_health_report,           # Helper para health checks
)
```

---

## 🚨 Patrones Comunes

### ETL con Observabilidad
```python
def etl_pipeline(run_id):
    monitor = get_monitor(run_id)
    logger.set_context(run_id=run_id)
    
    # Phase 1
    monitor.start_phase("load")
    try:
        # ... load logic ...
        monitor.record_rows("load", 100, 95, 5)
        monitor.end_phase("load", "success")
    except Exception as e:
        logger.error("Load failed", error=str(e))
        monitor.end_phase("load", "failed", str(e))
        raise
    
    # Phase 2
    monitor.start_phase("transform")
    try:
        # ... transform logic ...
        monitor.end_phase("transform", "success")
    except Exception as e:
        logger.error("Transform failed", error=str(e))
        monitor.end_phase("transform", "failed", str(e))
        raise
    
    # Validar
    dq = validate_data_quality(db)
    if dq["status"] == "failed":
        logger.critical("Data quality failed", issues=dq["critical"])
        return False
    
    logger.info("ETL completed successfully", report=monitor.get_report())
    return True
```

### Health Check en Loop
```python
import time
from datetime import datetime

db = SessionLocal()

while True:
    health = get_health_report(db)
    
    if health["status"] == "healthy":
        print(f"✅ [{datetime.now()}] All checks passed")
    elif health["status"] == "degraded":
        print(f"⚠️  [{datetime.now()}] Warnings present:")
        for alert in health["alerts"]:
            if alert["severity"] == "warning":
                print(f"   - {alert['name']}: {alert['message']}")
    else:
        print(f"❌ [{datetime.now()}] UNHEALTHY:")
        for alert in health["alerts"]:
            if alert["severity"] == "critical":
                print(f"   - {alert['name']}: {alert['message']}")
        # Enviar alerta crítica...
    
    time.sleep(300)  # Check cada 5 minutos
```

---

## 📚 Documentación Completa

- **ETAPA_5.md**: Documentación técnica completa (580 líneas)
- **ETAPA_5_COMPLETION.md**: Status de entrega (este archivo)
- **demo_etapa5.py**: Demo ejecutable

---

## ✅ Checklist Pre-Producción

- [ ] Ejecutar `pytest tests/ -v` → todos deben pasar
- [ ] Revisar `logs/app.log` → logs JSON bien formateados
- [ ] Probar `curl /health` → status healthy
- [ ] Ejecutar `demo_etapa5.py` → sin errores
- [ ] Revisar cobertura: `pytest --cov=app --cov-report=html`
- [ ] Verificar DB: `etl_runs` tiene registros
- [ ] Health checks automáticos cada 5 min
- [ ] Data quality checks post-ETL

---

## 🎯 Métricas Esperadas

```
✅ Test Coverage:      85-95%
✅ ETL Success Rate:   > 95%
✅ API Latency:        < 200ms (p95)
✅ Data Quality:       0 critical issues
✅ Health Status:      healthy
✅ Log Retention:      7 días mínimo
✅ Alert Response:     < 15 min críticas
```

---

**ETAPA 5**: ✅ COMPLETADA
**Status**: 🚀 PRODUCTION READY

Para preguntas o issues, revisar ETAPA_5.md
