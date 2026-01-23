#!/usr/bin/env python
"""
Script de prueba E2E para ETAPA 2.
Transforma los datos raw existentes a staging y muestra reportes.
"""
import sys
sys.path.insert(0, '/app')

from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.base import SessionLocal
from app.models.etl import ETLRun, RawCiclovias, StagingCiclovias
from etl.transform_staging import StagingTransformer

def test_etapa2_e2e():
    """Test E2E para ETAPA 2."""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("TEST E2E — ETAPA 2 (STAGING NORMALIZACIÓN)")
        print("=" * 80)
        
        # Obtener el run_id más reciente
        latest_run = db.query(ETLRun).order_by(ETLRun.started_at.desc()).first()
        if not latest_run:
            print("✗ No hay corridas ETL. Primero ejecuta ingesta.")
            return
        
        run_id = latest_run.run_id
        print(f"\n✓ Run ID encontrado: {run_id}")
        
        # Contar raw records
        raw_count = db.query(RawCiclovias).filter(
            RawCiclovias.run_id == run_id
        ).count()
        print(f"✓ Raw records: {raw_count}")
        
        # Ejecutar transformación
        print("\n[1] Ejecutando transformación a staging...")
        transformer = StagingTransformer(db)
        result = transformer.transform_run(run_id)
        
        print(f"✓ Status: {result['status']}")
        print(f"✓ Filas procesadas: {result['rows_processed']}")
        print(f"✓ Filas insertadas: {result['rows_inserted']}")
        print(f"✓ Filas fallidas: {result['rows_failed']}")
        
        # Obtener estadísticas de staging
        print("\n[2] Estadísticas de staging...")
        staging_count = db.query(StagingCiclovias).filter(
            StagingCiclovias.run_id == run_id
        ).count()
        valid_count = db.query(StagingCiclovias).filter(
            StagingCiclovias.run_id == run_id,
            StagingCiclovias.is_valid == True
        ).count()
        invalid_count = staging_count - valid_count
        
        print(f"✓ Total en staging: {staging_count}")
        print(f"✓ Válidos: {valid_count}")
        print(f"✓ Inválidos: {invalid_count}")
        print(f"✓ Tasa de validez: {(valid_count/staging_count*100):.2f}%")
        
        # Muestra 3 registros válidos
        print("\n[3] Ejemplos de registros válidos:")
        valid_records = db.query(StagingCiclovias).filter(
            StagingCiclovias.run_id == run_id,
            StagingCiclovias.is_valid == True
        ).limit(3).all()
        
        for rec in valid_records:
            print(f"\n  ID: {rec.id} (raw_id={rec.raw_id})")
            print(f"    - Nombre: {rec.nombre_normalized}")
            print(f"    - Tipo: {rec.tipo_normalized}")
            print(f"    - Estado: {rec.estado_normalized}")
            print(f"    - Extensión: {rec.extension_km_numeric} km")
        
        # Muestra 3 registros inválidos
        if invalid_count > 0:
            print(f"\n[4] Ejemplos de registros inválidos:")
            invalid_records = db.query(StagingCiclovias).filter(
                StagingCiclovias.run_id == run_id,
                StagingCiclovias.is_valid == False
            ).limit(3).all()
            
            for rec in invalid_records:
                print(f"\n  ID: {rec.id} (raw_id={rec.raw_id})")
                print(f"    - Nombre: {rec.nombre_normalized}")
                if rec.quality_flags:
                    print(f"    - Flags: {rec.quality_flags}")
                if rec.validation_warnings:
                    print(f"    - Warnings: {rec.validation_warnings[:2]}")
        
        # Estadísticas de flags
        print(f"\n[5] Análisis de flags de calidad...")
        
        staging_with_flags = db.query(StagingCiclovias).filter(
            StagingCiclovias.run_id == run_id,
            StagingCiclovias.quality_flags != None
        ).all()
        
        if staging_with_flags:
            flag_counts = {}
            for record in staging_with_flags:
                if record.quality_flags:
                    for flag_name in record.quality_flags.keys():
                        flag_counts[flag_name] = flag_counts.get(flag_name, 0) + 1
            
            print("  Top flags:")
            for flag_name, count in sorted(flag_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
                print(f"    - {flag_name}: {count} registros")
        else:
            print("  ✓ No hay flags de calidad")
        
        # Test de categorías normalizadas
        print(f"\n[6] Test de normalización de categorías...")
        tipo_variants = db.execute(text("""
            SELECT DISTINCT tipo_normalized, COUNT(*) as count
            FROM stg_ciclovias
            WHERE run_id = :run_id AND tipo_normalized IS NOT NULL
            GROUP BY tipo_normalized
            ORDER BY count DESC
        """), {"run_id": run_id}).fetchall()
        
        print("  Tipos normalizados:")
        for tipo, count in tipo_variants[:5]:
            print(f"    - {tipo}: {count} registros")
        
        estado_variants = db.execute(text("""
            SELECT DISTINCT estado_normalized, COUNT(*) as count
            FROM stg_ciclovias
            WHERE run_id = :run_id AND estado_normalized IS NOT NULL
            GROUP BY estado_normalized
            ORDER BY count DESC
        """), {"run_id": run_id}).fetchall()
        
        print("  Estados normalizados:")
        for estado, count in estado_variants[:5]:
            print(f"    - {estado}: {count} registros")
        
        print("\n" + "=" * 80)
        print("✓✓✓ TEST E2E COMPLETADO EXITOSAMENTE ✓✓✓")
        print("=" * 80)
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    test_etapa2_e2e()
