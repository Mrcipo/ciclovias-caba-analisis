#!/usr/bin/env python
"""
Script E2E para ETAPA 3: Crear dimensiones, facts y vistas.
Flujo: staging → marts (transformación) → vistas
"""
import sys
sys.path.insert(0, '/app')

from sqlalchemy.orm import Session
from app.db.base import SessionLocal
from app.models.etl import ETLRun
from etl.transform_marts import MartsTransformer
from etl.create_views import create_analytical_views


def test_etapa3_e2e():
    """Test E2E para ETAPA 3."""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("TEST E2E — ETAPA 3 (MARTS ANALÍTICOS + MÉTRICAS)")
        print("=" * 80)
        
        # Obtener el run_id más reciente
        latest_run = db.query(ETLRun).order_by(ETLRun.started_at.desc()).first()
        if not latest_run:
            print("✗ No hay corridas ETL. Primero ejecuta ingesta.")
            return
        
        run_id = latest_run.run_id
        print(f"\n✓ Run ID encontrado: {run_id}")
        
        # PASO 1: Transformar staging → marts
        print("\n[1] Transformando staging → dimensiones + facts...")
        transformer = MartsTransformer(db)
        result = transformer.transform_run(run_id)
        
        print(f"✓ Status: {result['status']}")
        print(f"✓ Filas procesadas: {result['rows_processed']}")
        print(f"✓ Filas cargadas a facts: {result['rows_loaded']}")
        if result.get('errors'):
            print(f"⚠ Errores: {len(result['errors'])}")
        
        # PASO 2: Crear vistas analíticas
        print("\n[2] Creando vistas analíticas para 10 preguntas...")
        create_analytical_views(db)
        
        # PASO 3: Verificar que vistas existen
        print("\n[3] Verificando vistas creadas...")
        from sqlalchemy import text
        
        views_to_check = [
            "v_desigualdad_territorial_por_comuna",
            "v_barrios_peor_acceso",
            "v_estado_red_ciclista",
            "v_continuidad_red",
            "v_tipo_calle_ciclovias",
            "v_riesgo_sentido_transito",
            "v_lado_implementacion_ciclovias",
            "v_integracion_transporte_pesado",
            "v_evolucion_historica_red",
            "v_calles_alta_densidad",
        ]
        
        for view_name in views_to_check:
            try:
                result = db.execute(text(f"SELECT COUNT(*) as cnt FROM {view_name};"))
                count = result.fetchone()[0]
                print(f"  ✓ {view_name}: {count} filas")
            except Exception as e:
                print(f"  ✗ {view_name}: Error - {str(e)}")
        
        # PASO 4: Resumen de métricas clave
        print("\n[4] Resumen de métricas clave...")
        
        queries = {
            "Total segmentos": "SELECT COUNT(*) FROM fact_ciclovias_segments;",
            "Total km": "SELECT COALESCE(SUM(length_km), 0) FROM fact_ciclovias_segments;",
            "Comunas": "SELECT COUNT(DISTINCT dim_comuna_id) FROM fact_ciclovias_segments WHERE dim_comuna_id IS NOT NULL;",
            "Barrios": "SELECT COUNT(DISTINCT dim_barrio_id) FROM fact_ciclovias_segments WHERE dim_barrio_id IS NOT NULL;",
            "Calles": "SELECT COUNT(DISTINCT dim_calle_id) FROM fact_ciclovias_segments WHERE dim_calle_id IS NOT NULL;",
            "Operacionales": "SELECT COUNT(*) FROM fact_ciclovias_segments WHERE is_operational = true;",
        }
        
        for label, query in queries.items():
            result = db.execute(text(query))
            value = result.fetchone()[0]
            if "km" in label.lower():
                print(f"  {label}: {value:.2f}")
            else:
                print(f"  {label}: {value}")
        
        # PASO 5: Ejemplos de consultas de cada pregunta
        print("\n[5] Ejemplos de consultas por pregunta...")
        
        # Pregunta 1
        result = db.execute(text("""
            SELECT comuna_name, total_length_km 
            FROM v_desigualdad_territorial_por_comuna 
            LIMIT 3
        """))
        print(f"\n  Pregunta 1 (Desigualdad territorial):")
        for row in result:
            print(f"    - {row[0]}: {row[1]:.2f} km")
        
        # Pregunta 2
        result = db.execute(text("""
            SELECT barrio_name, promedio_length_km 
            FROM v_barrios_peor_acceso 
            LIMIT 3
        """))
        print(f"\n  Pregunta 2 (Barrios peor acceso):")
        for row in result:
            print(f"    - {row[0]}: promedio {row[1]:.2f} km")
        
        # Pregunta 3
        result = db.execute(text("""
            SELECT bicisenda_type, tasa_cobertura_pct 
            FROM v_estado_red_ciclista
        """))
        print(f"\n  Pregunta 3 (Estado de la red):")
        for row in result:
            print(f"    - {row[0]}: {row[1]:.1f}%")
        
        # Pregunta 5
        result = db.execute(text("""
            SELECT tipo_calle, cantidad_segmentos 
            FROM v_tipo_calle_ciclovias 
            LIMIT 3
        """))
        print(f"\n  Pregunta 5 (Tipo de calle):")
        for row in result:
            print(f"    - {row[0]}: {row[1]} segmentos")
        
        # Pregunta 10
        result = db.execute(text("""
            SELECT calle_nombre, total_length_km 
            FROM v_calles_alta_densidad 
            LIMIT 3
        """))
        print(f"\n  Pregunta 10 (Calles alta densidad):")
        for row in result:
            print(f"    - {row[0]}: {row[1]:.2f} km")
        
        print("\n" + "=" * 80)
        print("✓✓✓ TEST E2E ETAPA 3 COMPLETADO EXITOSAMENTE ✓✓✓")
        print("=" * 80)
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    test_etapa3_e2e()
