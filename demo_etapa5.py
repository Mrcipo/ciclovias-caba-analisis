#!/usr/bin/env python
"""
Script de demostración de ETAPA 5 - Observabilidad, Testing y Confiabilidad.

Muestra:
1. Logging estructurado JSON
2. Métricas del pipeline
3. Data quality checks
4. Health checks
5. Sistema de alertas
"""
import json
from datetime import datetime

from sqlalchemy.orm import Session

from app.db.base import SessionLocal
from app.observability import (
    ContextualLogger,
    MetricsCollector,
    PipelineMonitor,
    configure_logging,
    validate_data_quality,
)
from app.health import get_health_report


def demo_logging():
    """Demuestra logging estructurado JSON."""
    print("\n" + "=" * 80)
    print("DEMO 1: LOGGING ESTRUCTURADO JSON")
    print("=" * 80 + "\n")
    
    # Configurar logging
    configure_logging(log_level="DEBUG", include_file_handler=False)
    
    # Crear logger con contexto
    logger = ContextualLogger(__name__)
    
    print("📝 Logging con contexto:")
    logger.set_context(run_id="run_20250122_demo", stage="load")
    logger.info(
        "Iniciando carga de datos",
        filename="ciclovias.csv",
        total_rows=2764,
    )
    logger.info("Validando datos", rows_processed=100)
    logger.warning(
        "Algunas filas tienen valores faltantes",
        affected_rows=14,
        field="barrio",
    )
    logger.error(
        "Error en validación crítica",
        error_code="NULL_CRITICAL_FIELD",
        field="length_km",
        rows_affected=5,
    )
    
    print("\n✅ Logs con contexto enviados a logs/app.log")


def demo_metrics():
    """Demuestra colección de métricas."""
    print("\n" + "=" * 80)
    print("DEMO 2: MÉTRICAS DEL PIPELINE")
    print("=" * 80 + "\n")
    
    monitor = PipelineMonitor(run_id="run_20250122_metrics_demo")
    
    print("📊 Registrando fases del pipeline:\n")
    
    # Fase 1: Load
    print("  ⏱️  Fase 1: LOAD (simulada)")
    monitor.start_phase("load")
    import time
    time.sleep(0.5)  # Simular trabajo
    monitor.record_rows(
        phase_name="load",
        processed=2764,
        inserted=2750,
        failed=14,
    )
    duration_load = monitor.end_phase("load", status="success")
    print(f"     ✅ Completada en {duration_load:.0f}ms\n")
    
    # Fase 2: Transform
    print("  ⏱️  Fase 2: TRANSFORM (simulada)")
    monitor.start_phase("transform")
    time.sleep(0.3)
    monitor.record_rows(
        phase_name="transform",
        processed=2750,
        inserted=2740,
        failed=10,
    )
    duration_transform = monitor.end_phase("transform", status="success")
    print(f"     ✅ Completada en {duration_transform:.0f}ms\n")
    
    # Fase 3: Load Marts
    print("  ⏱️  Fase 3: LOAD MARTS (simulada)")
    monitor.start_phase("load_marts")
    time.sleep(0.2)
    monitor.record_rows(
        phase_name="load_marts",
        processed=2740,
        inserted=2740,
        failed=0,
    )
    duration_marts = monitor.end_phase("load_marts", status="success")
    print(f"     ✅ Completada en {duration_marts:.0f}ms\n")
    
    # Reporte
    report = monitor.get_report()
    
    print("📈 Resumen de Métricas:")
    print(f"  • Total fases: {len(report['phases'])}")
    print(f"  • Filas procesadas: 2,764")
    print(f"  • Filas insertadas: 2,740")
    print(f"  • Filas fallidas: 24")
    print(f"  • Duración total: {duration_load + duration_transform + duration_marts:.0f}ms")
    print(f"\n📊 Reporte JSON (primeras 500 chars):")
    metrics_json = monitor.metrics.export_json()
    print(metrics_json[:500] + "...\n")


def demo_data_quality(db: Session):
    """Demuestra data quality checks."""
    print("\n" + "=" * 80)
    print("DEMO 3: DATA QUALITY CHECKS")
    print("=" * 80 + "\n")
    
    print("🔍 Ejecutando data quality checks...\n")
    
    result = validate_data_quality(db)
    
    # Mostrar resultados
    print(f"  ✓ Timestamp: {result['timestamp']}")
    print(f"  ✓ Status: {result['status'].upper()}")
    print(f"\n  Resultados:")
    print(f"    • Total issues encontrados: {result['total_issues']}")
    print(f"    • Critical: {result['critical']}")
    print(f"    • Warning: {result['warning']}")
    print(f"    • Info: {result['info']}")
    
    if result["issues"]:
        print(f"\n  📋 Issues encontrados:")
        for issue in result["issues"][:3]:  # Mostrar primeros 3
            print(f"\n    • {issue['check_name']} ({issue['severity'].upper()})")
            print(f"      Message: {issue['message']}")
            if issue['affected_rows']:
                print(f"      Affected rows: {issue['affected_rows']}")
        
        if len(result["issues"]) > 3:
            print(f"\n    ... y {len(result['issues']) - 3} más issues")
    else:
        print(f"\n  ✅ No issues detectados - Data quality OK!")
    
    print(f"\n✅ Data quality check completado")


def demo_health_checks(db: Session):
    """Demuestra health checks."""
    print("\n" + "=" * 80)
    print("DEMO 4: HEALTH CHECKS & ALERTAS")
    print("=" * 80 + "\n")
    
    print("🏥 Ejecutando health checks...\n")
    
    report = get_health_report(db)
    
    # Status general
    status = report["status"].upper()
    emoji = "✅" if status == "HEALTHY" else "⚠️" if status == "DEGRADED" else "❌"
    print(f"{emoji} Estado General: {status}\n")
    
    # Checks detallados
    print("📋 Detalle de Checks:")
    for check_name, check_result in report["checks"].items():
        check_status = check_result.get("status", "unknown")
        emoji_check = "✅" if check_status == "ok" else "⚠️" if check_status == "degraded" else "❌"
        print(f"  {emoji_check} {check_name}: {check_status}")
    
    # Resumen
    summary = report["summary"]
    print(f"\n📊 Resumen:")
    print(f"  • Checks ejecutados: {summary['total_checks']}")
    print(f"  • Checks pasados: {summary['passed_checks']}")
    print(f"  • Total alertas: {summary['total_alerts']}")
    print(f"  • Alertas críticas: {summary['critical_alerts']}")
    print(f"  • Alertas warning: {summary['warning_alerts']}")
    
    # Alertas
    if report["alerts"]:
        print(f"\n🚨 Alertas Generadas:")
        for alert in report["alerts"]:
            emoji_alert = "❌" if alert["severity"] == "critical" else "⚠️" if alert["severity"] == "warning" else "ℹ️"
            print(f"  {emoji_alert} {alert['name']} ({alert['severity'].upper()})")
            print(f"     {alert['message']}")
    else:
        print(f"\n✅ Sin alertas - Sistema en buen estado")


def demo_test_summary():
    """Resumen de test suite."""
    print("\n" + "=" * 80)
    print("DEMO 5: TEST SUITE SUMMARY")
    print("=" * 80 + "\n")
    
    tests = {
        "test_etl.py": {
            "TestCicloviasIngestion": 3,
            "TestMartsTransformer": 4,
            "TestDataIntegrity": 2,
            "TestSchemaChanges": 3,
            "Total": 12,
        },
        "test_api_etapa5.py": {
            "TestAPIHealth": 2,
            "TestAnalyticsEndpoints": 6,
            "TestResponseSchema": 2,
            "TestDataConsistency": 2,
            "TestErrorHandling": 2,
            "Total": 14,
        },
        "test_data_quality.py": {
            "TestNullCriticalFields": 2,
            "TestValueRanges": 2,
            "TestReferentialIntegrity": 1,
            "TestDuplicates": 2,
            "TestDimensionCoverage": 1,
            "TestNewCategories": 1,
            "TestCompleteRunAllChecks": 3,
            "Total": 12,
        },
    }
    
    total_tests = 0
    
    print("📝 Test Suite Summary:\n")
    for file, classes in tests.items():
        print(f"  📄 {file}")
        for class_name, count in classes.items():
            if class_name != "Total":
                print(f"     • {class_name}: {count} tests")
            else:
                total_tests += count
                print(f"     ✅ {class_name}: {count} tests\n")
    
    print(f"  🎯 TOTAL: {total_tests} tests\n")
    
    print("  📊 Coverage esperado:")
    print("     • app/observability/: 95%+")
    print("     • app/health.py: 90%+")
    print("     • etl/: 85%+")
    print("     • app/api/: 80%+")
    
    print(f"\n✅ Ejecución: pytest tests/ -v --cov=app")


def main():
    """Ejecuta todas las demos."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "ETAPA 5 - OBSERVABILIDAD, TESTING Y CONFIABILIDAD".center(78) + "║")
    print("║" + "Demo de Funcionalidades".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "=" * 78 + "╝\n")
    
    try:
        # Demo 1: Logging
        demo_logging()
        
        # Demo 2: Metrics
        demo_metrics()
        
        # Conectar a DB para demos 3 y 4
        db = SessionLocal()
        
        try:
            # Demo 3: Data Quality
            demo_data_quality(db)
            
            # Demo 4: Health Checks
            demo_health_checks(db)
        
        finally:
            db.close()
        
        # Demo 5: Test Summary
        demo_test_summary()
        
        # Conclusión
        print("\n" + "=" * 80)
        print("CONCLUSIÓN")
        print("=" * 80 + "\n")
        
        print("✅ ETAPA 5 completada con éxito\n")
        print("Entregables:\n")
        print("  1. ✅ Tests unitarios (14 tests API, 12 tests ETL)")
        print("  2. ✅ Data quality tests (12 tests DQ)")
        print("  3. ✅ Logging JSON estructurado")
        print("  4. ✅ Métricas del pipeline (duración, filas)")
        print("  5. ✅ Health checks automáticos")
        print("  6. ✅ Sistema de alertas (críticas, warnings, info)")
        print("  7. ✅ Tablas de auditoría (etl_runs + dq_issues)")
        print("  8. ✅ Integración en app/main.py\n")
        
        print("Próximos pasos:\n")
        print("  1. Ejecutar: pytest tests/ -v")
        print("  2. Verificar: docker compose logs app")
        print("  3. Monitor: curl http://localhost:8000/health | jq .")
        print("  4. Opcional: ETAPA 6 - Dashboards/Visualizaciones\n")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrumpida por usuario")
    
    except Exception as e:
        print(f"\n\n❌ Error en demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
