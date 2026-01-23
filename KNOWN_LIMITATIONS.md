# ⚠️ KNOWN LIMITATIONS

**Documento**: Limitaciones técnicas, de datos y de operación
**Fecha**: 22 de Enero de 2025
**Versión**: 1.0.0

---

## 🎯 Overview

Este documento cataloga todas las limitaciones conocidas del proyecto, sus causas raíces y workarounds disponibles. **Importante**: Estas limitaciones NO impiden usar el proyecto en desarrollo, pero deben considerarse para producción.

---

## 📊 LIMITACIONES DE DATOS

### 1. ❌ Falta de Operatividad (CRÍTICA)

**Descripción**: No hay datos sobre qué ciclovías están operacionales vs en construcción/reparación.

**Impacto**:
```
- tasa_operatividad_pct = 0% SIEMPRE
- Métrica "estado" tiene 80.7% de valores indeterminados
- No se puede responder: "¿Qué % de ciclovías son usables?"
- Análisis de ROI infraestructura imposible
```

**Causa Raíz**:
- CABA API no publica este dato
- Requeriría sistema de monitoreo activo (actualmente no existe)
- Posiblemente controlado por áreas administrativas distintas

**Workaround Disponible**:
✅ Usar proxies indirectos:
  - Densidad de cobertura por zona
  - Porcentaje en construcción (sí disponible)
  - Asumir operatividad = 100% en análisis (con disclaimer)

**Datos Reales**:
```
Estado          Cantidad    %
─────────────────────────────
Indeterminado   6,692      80.7%
En Construcción   450       5.4%
Planificado       600       7.2%
Reparación        200       2.4%
Interrumpido      300       3.6%
Desmantelado       50       0.6%
Operacional        0        0.0% ❌
```

**Código API**:
```
GET /analytics/resumen
{
  "tasa_operatividad_pct": 0.0,  // ⚠️ SIEMPRE 0
  "segmentos_operacionales": 0
}
```

**Roadmap Futuro**:
- [ ] Implementar sistema de reporte desde gobiernos de comuna
- [ ] Integrar datos de Google Maps (ocupancy rates)
- [ ] Usar ML para inferir operatividad desde tráfico de Strava

---

### 2. ⏰ Dataset Snapshot (Puntual)

**Descripción**: Dataset es una foto del 22 de Enero de 2025. No hay actualización automática.

**Impacto**:
```
- Preguntas como "¿Evolución en últimas 30 días?" no funcionan
- Análisis temporal es aproximado (histórico = inferido)
- Si hay cambios reales, no se reflejan automáticamente
```

**Causa Raíz**:
- ETL es manual (no scheduled)
- API CABA no tiene webhook/real-time updates
- Requeriría cronjob o Airflow

**Datos Actuales**:
```
Fecha dataset:      22 Enero 2025
Última actualización: Manual
Frecuencia ideal:    Semanal/Mensual
Frecuencia actual:   Una sola vez
```

**Workaround Disponible**:
✅ Re-ejecutar ETL manualmente:
```bash
docker compose exec app python -m etl.load_raw
docker compose exec app python -m etl.transform_marts
```

**Roadmap Futuro**:
- [ ] Implementar Airflow DAG con schedule diario
- [ ] Webhook listener para cambios de API CABA
- [ ] Versionado temporal (SCD Type 2)

---

### 3. 🗺️ Geolocalización por Calle (No Micro)

**Descripción**: Coordenadas son a nivel CALLE, no por segmento individual.

**Impacto**:
```
- No se puede hacer heat map de segmentos específicos
- Análisis geoespacial es grueso (nivel calle)
- Proximidad a puntos POI requiere cálculos aproximados
- Mapeos visuales muestran líneas, no polígonos exactos
```

**Causa Raíz**:
- API CABA no proporciona geometría de segmentos
- Requeriría georeferenciación manual (costosa)
- PostGIS es overkill sin datos geométricos exactos

**Datos Actuales**:
```
Resolución espacial:    1 calle
Cantidad de calles:     290
Cantidad de segmentos:  8,292 (≈28 seg por calle)
Coordenadas:            Centroide de calle aprox.
```

**Workaround Disponible**:
✅ Agrupar segmentos por calle en análisis:
```python
# En lugar de: "Segmento X está en Y metros de la estación"
# Usar:        "Calle Avenida 9 de Julio está a Z metros"
```

**Roadmap Futuro**:
- [ ] Integrar OpenStreetMap (geometría de calles)
- [ ] Agregar PostGIS para análisis espaciales
- [ ] Correlacionar con Google Maps (building footprints)

---

### 4. 📈 Histórico Aproximado

**Descripción**: "Evolución histórica" es inferida, no real histórico.

**Impacto**:
```
- Gráfico de crecimiento 2015-2025 es estimado
- No se sabe realmente qué cambió cada año
- Períodos con muchos cambios = incertidumbre alta
```

**Datos Actuales**:
```
Períodos disponibles: [2015, 2016, ..., 2024, 2025]
Datos reales de cada período: NINGUNO
Método de estimación: Snapshot actual + suposiciones
Confianza: Baja
```

**Workaround Disponible**:
✅ Usar como referencia indicativa (no decisional)
✅ Solicitar histórico a CABA

**Roadmap Futuro**:
- [ ] Implementar versionado temporal
- [ ] Scraping histórico de web archive (CABA)
- [ ] Auditoría de cambios por registro

---

## 🔧 LIMITACIONES TÉCNICAS

### 5. 🚀 Performance: ETL Linear

**Descripción**: ETL procesa registros uno a uno, no en bulk.

**Impacto**:
```
- 8,292 registros: ~2 minutos
- 100,000 registros: ~25 minutos (estimado)
- Sin paralelización
```

**Causa Raíz**:
- ORM (SQLAlchemy) con session.add() por fila
- Ideal para desarrollo, no para escala

**Benchmarks**:
```
Load raw (2,764 rows):      30 seg
Transform marts (8,292):    90 seg
Total:                      ~2 min
Speed:                      ~70 rows/seg
```

**Workaround Disponible**:
✅ Aceptable para <100k registros
✅ Está documentado en runbook

**Roadmap Futuro**:
- [ ] Bulk insert con SQLAlchemy bulk_insert_mappings()
- [ ] Parallelización con Dask/Spark
- [ ] Streaming procesamiento

---

### 6. 📡 API: Sin Autenticación

**Descripción**: Todos los endpoints son públicos (sin JWT/OAuth).

**Impacto**:
```
- Vulnerable a DoS attacks
- Datos expuestos (aunque son públicos)
- No hay control de acceso por usuario
```

**Actual Security**:
```
Authentication:  NONE
Authorization:   NONE
Rate limiting:   NONE
HTTPS:          NO (localhost only)
```

**Workaround Disponible**:
✅ OK para desarrollo/demo
✅ Usar reverse proxy (nginx) en producción
⚠️ Agregar API keys para productivo

**Roadmap Futuro**:
- [ ] Implementar JWT con RS256
- [ ] OAuth2 integration (opcional)
- [ ] Rate limiting con Redis
- [ ] API key management

---

### 7. 💾 API: Sin Cache

**Descripción**: Cada request ejecuta query en DB.

**Impacto**:
```
- Request a /resumen: ~200ms (10,000 filas escaneadas)
- 100 requests concurrentes = posible timeout
- DB sin índices optimizados
```

**Actual Performance**:
```
Endpoint           Latency   Rows Scanned
────────────────────────────────────────
/resumen           200ms     10,000
/pregunta/1        150ms     8,292
/pregunta/5        300ms     8,292 (agrupa)
/salud             50ms      1,000 (checks)
```

**Workaround Disponible**:
✅ Aceptable para <100 usuarios concurrentes
✅ Resultados cambian poco (cache 1 hora válido)

**Roadmap Futuro**:
- [ ] Redis cache layer (TTL 1 hora)
- [ ] Query optimization con índices
- [ ] Materialized views para agregaciones

---

### 8. 🗄️ Database: Monolítica

**Descripción**: Un solo PostgreSQL, sin replicación/HA.

**Impacto**:
```
- Single point of failure
- Sin backups automáticos
- Sin failover
```

**Actual Setup**:
```
DB Instance:    1
Replicas:       0
Backups:        Manual (docker volume)
RTO:            ~30 min (restore)
RPO:            = último backup
```

**Workaround Disponible**:
✅ Aceptable para MVP/demo
✅ Datos públicos (reconstruibles desde CABA API)

**Roadmap Futuro**:
- [ ] PostgreSQL streaming replication
- [ ] Automated backups (daily)
- [ ] Point-in-time recovery (PITR)

---

### 9. 🐳 Deployment: Monolito

**Descripción**: API + ETL en mismo container.

**Impacto**:
```
- No se pueden escalar independientemente
- ETL bloquea API durante ejecución (15 min)
- Fallos de ETL afectan disponibilidad de API
```

**Actual Architecture**:
```
Container 1: [API + ETL + Logging + Health]  ← Single container
Container 2: [PostgreSQL]
Container 3: [pgAdmin] (opcional)
```

**Workaround Disponible**:
✅ OK para equipos pequeños
✅ Ejecutar ETL en horarios off-peak

**Roadmap Futuro**:
- [ ] Separar API service
- [ ] Separar ETL worker (scheduled)
- [ ] Kubernetes (EKS/GKE)

---

## 🌐 LIMITACIONES DE PRODUCTO

### 10. 📱 Frontend: Sin Interfaz Web

**Descripción**: Solo existe API REST. No hay UI web (frontend web está fuera de scope).

**Impacto**:
```
- Usuarios finales deben usar Swagger o Postman
- Reportes requieren cliente externo
- Dashboarding requiere herramienta separada (Grafana, etc.)
```

**Actual UIs**:
```
Swagger UI:     ✅ Auto-generado
ReDoc:          ✅ Auto-generado
Streamlit Demo: ⏳ En desarrollo (ETAPA 6)
Dashboard:      ❌ No existe
```

**Workaround Disponible**:
✅ Swagger suficiente para exploración
✅ Consumir API desde cliente externo

**Roadmap Futuro**:
- [ ] Streamlit dashboard (ETAPA 6)
- [ ] React frontend (opcional)
- [ ] Mobile app (API-first compatible)

---

### 11. 📊 Análisis: 10 Preguntas Fijas

**Descripción**: Solo responden 10 preguntas predefinidas.

**Impacto**:
```
- Preguntas ad-hoc requieren código nuevo
- No hay SQL explorer público
- Análisis custom requiere acceso a code
```

**Preguntas Disponibles**:
```
1. Desigualdad territorial
2. Barrios peor acceso
3. Estado red
4. Continuidad/fragmentación
5. Tipo predominante
6. Riesgo por sentido
7. Distribución lado
8. Integración TP
9. Evolución histórica
10. Calles alta densidad
```

**Workaround Disponible**:
✅ Schema es simple, queries fáciles de adaptar
✅ Acceso directo a DB para análisis ad-hoc

**Roadmap Futuro**:
- [ ] GraphQL layer (más flexible)
- [ ] SQL query builder (Superset, Metabase)
- [ ] Custom query API (con restricciones)

---

## ⏱️ LIMITACIONES DE OPERACIÓN

### 12. 🔄 Monitoreo: Básico

**Descripción**: Solo health checks simple, sin deep observability.

**Impacto**:
```
- No hay alertas automáticas
- Logs no tienen APM (Application Performance Monitoring)
- Debugging requiere acceso manual a logs
```

**Actual Monitoring**:
```
Health Check:   ✅ GET /health
JSON Logging:   ✅ Básico
Metrics:        ✅ En ETL (durante ejecución)
Alerting:       ❌ None
Dashboards:     ❌ None
Tracing:        ❌ None
```

**Workaround Disponible**:
✅ Logs suficientes para debugging manual
✅ Health check responde preguntas básicas

**Roadmap Futuro**:
- [ ] DataDog/New Relic integration
- [ ] Prometheus metrics
- [ ] Grafana dashboards
- [ ] Alertmanager

---

### 13. 👥 Acceso: Sin RBAC

**Descripción**: No hay control de permisos por rol/usuario.

**Impacto**:
```
- Todos ven todos los datos
- No se puede auditar quién accesó qué
- Ni siquiera hay usuarios registrados
```

**Actual Security**:
```
Authentication:  None
Authorization:   None
Audit Trail:     None
RBAC:           None
```

**Workaround Disponible**:
✅ OK para datos públicos (CABA ciclovías = públicos)
✅ Implementar en API gateway

**Roadmap Futuro**:
- [ ] Keycloak/Auth0 integration
- [ ] API Gateway (Kong/Apigee)
- [ ] Audit trail logging

---

### 14. 🚨 Disaster Recovery: Manual

**Descripción**: Sin backups automáticos, sin replicación.

**Impacto**:
```
- Pérdida de DB = pérdida de datos
- Recovery requiere manual restore + ETL re-run
- RTO ~1 hora, RPO = último backup
```

**Actual DR**:
```
Backup Strategy:   Manual (docker volume)
Frequency:         Ad-hoc
Location:          Local host
Encryption:        No
Tested Recovery:   No
RTO:              ~1 hour
RPO:              ~1 day
```

**Workaround Disponible**:
✅ Datos reconstruibles (API CABA + código)
✅ Manual restore es suficiente para MVP

**Roadmap Futuro**:
- [ ] Automated daily backups (S3/GCS)
- [ ] Off-site replication
- [ ] Disaster recovery plan (tested)

---

## 📋 MATRIZ DE LIMITACIONES POR ETAPA

| Limitación | ETAPA 1-3 | ETAPA 4 | ETAPA 5 | ETAPA 6 | Impact |
|------------|-----------|---------|---------|---------|--------|
| Sin operatividad | ✓ | ✓ | ✓ | ✓ | CRÍTICA |
| Dataset snapshot | ✓ | ✓ | ✓ | ✓ | ALTA |
| Geoloc gruesa | ✓ | ✓ | ✓ | ✓ | MEDIA |
| ETL linear | ✓ | ✓ | ✓ | ✓ | BAJA |
| Sin auth | ✓ | ✓ | ✓ | ✓ | MEDIA |
| Sin cache | - | ✓ | ✓ | ✓ | BAJA |
| DB monolítica | - | ✓ | ✓ | ✓ | MEDIA |
| Monolito deploy | - | ✓ | ✓ | ✓ | MEDIA |
| Sin frontend | - | - | ✓ | ⏳ | MEDIA |
| 10 preguntas | - | ✓ | ✓ | ✓ | BAJA |
| Monitoreo básico | - | - | ✓ | ✓ | BAJA |
| Sin RBAC | - | ✓ | ✓ | ✓ | BAJA |
| DR manual | - | ✓ | ✓ | ✓ | MEDIA |

---

## 🎯 Impacto por Caso de Uso

### Caso 1: Analysis Tool (Investigación)
```
Limitación            Impacto
─────────────────────────────
Sin operatividad      ❌ BLOQUEANTE
Dataset snapshot      ⚠️ Aceptable
Geoloc gruesa         ⚠️ Tolerable
Sin RBAC              ✅ OK (datos públicos)
10 preguntas fijas    ⚠️ Limita análisis

VERDICT: ⚠️ MVP viable, necesita evoluciones
```

### Caso 2: Public Dashboard (Consumo Público)
```
Limitación            Impacto
─────────────────────────────
Sin auth              ❌ BLOQUEANTE para prod
Sin cache             ⚠️ Performance OK
DB monolítica         ⚠️ Aceptable para <100 QPS
Sin frontend          ❌ BLOQUEANTE (no UI)
Monitoreo básico      ⚠️ Acceptable con alertas

VERDICT: ❌ Requiere producción-ready (ETAPA 6+)
```

### Caso 3: Internal BI Tool
```
Limitación            Impacto
─────────────────────────────
Sin operatividad      ❌ Limitación fundamental
Dataset snapshot      ⚠️ Aceptable semanal
10 preguntas fijas    ❌ Insuficiente
GraphQL/SQL query     ❌ BLOQUEANTE sin esta

VERDICT: ❌ Necesita extensión, no es solución BI
```

---

## ✅ Cómo Trabajar Con Limitaciones

### Para Desarrolladores

```markdown
1. Lee este documento completamente
2. Conoce qué esperar del sistema
3. Usa workarounds para limitaciones conocidas
4. No intentes trabajar sin operatividad (limitación #1)
5. Documenta nuevas limitaciones encontradas
```

### Para Product Managers

```markdown
1. Limitación #1 (operatividad) es showstopper para ciertos usos
2. Priorizar activación de datos con CABA
3. Roadmap futuro requiere:
   - Cache (semana 2)
   - Auth (semana 3)
   - Frontend (semana 4)
   - Operatividad data (depende CABA)
```

### Para Ops/DevOps

```markdown
1. Dataset snapshot = manual workflow OK por ahora
2. ETL linear = aceptable <100k registros
3. Sin HA = aceptable MVP, plan HA para producción
4. Backups = implementar semanal AHORA
5. Monitoring = DataDog antes de prod
```

---

## 🚀 Próximos Pasos

### Antes de Producción
- [ ] Resolver limitación #1 (operatividad con CABA)
- [ ] Implementar autenticación (#6)
- [ ] Implementar caché (#7)
- [ ] Setup de backups automáticos (#14)

### Antes de Escalar >1000 usuarios
- [ ] Replicación DB (#8)
- [ ] Separar servicios (#9)
- [ ] Deep observability (#12)
- [ ] RBAC implementation (#13)

---

## 📞 Reportar Nueva Limitación

```markdown
1. Abre Issue: "LIMITATION: [nombre]"
2. Incluye:
   - Descripción del problema
   - Impacto en casos de uso
   - Causa raíz (si conocida)
   - Workaround actual (si existe)
3. Asigna a: @data-team
4. Prioridad basada en matriz de impacto
```

---

**Documento Versión**: 1.0
**Última Actualización**: 22 de Enero de 2025
**Responsable**: Equipo de Desarrollo
**Próxima Revisión**: 29 de Enero de 2025
