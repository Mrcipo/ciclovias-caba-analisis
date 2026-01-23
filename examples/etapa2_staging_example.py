"""
Ejemplo de uso E2E para ETAPA 2 - Staging (normalización).
Flujo: Ingestar CSV → Transformar a Staging → Reportes de calidad
"""
import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000/api/v1"

def example_workflow():
    """Ejemplo completo del workflow de ETAPA 2."""
    
    print("=" * 80)
    print("ETAPA 2 — STAGING (NORMALIZACIÓN)")
    print("=" * 80)
    
    # Paso 1: Ingestar datos (asume que existe data/ciclovias.csv)
    print("\n1. INGESTA de datos (raw)")
    print("-" * 80)
    
    csv_file = Path("/app/data/ciclovias.csv")
    if csv_file.exists():
        with open(csv_file, "rb") as f:
            files = {"file": ("ciclovias.csv", f, "text/csv")}
            params = {"dataset_version": "v1.0"}
            response = requests.post(f"{BASE_URL}/etl/ingest/ciclovias", files=files, params=params)
        
        if response.status_code == 200:
            ingest_result = response.json()
            print(f"✓ Ingesta exitosa")
            print(f"  - Run ID: {ingest_result['run_id']}")
            print(f"  - Filas procesadas: {ingest_result['rows_processed']}")
            print(f"  - Filas insertadas: {ingest_result['rows_inserted']}")
            print(f"  - Filas fallidas: {ingest_result['rows_failed']}")
            run_id = ingest_result['run_id']
        else:
            print(f"✗ Error en ingesta: {response.text}")
            return
    else:
        print(f"⚠ Archivo {csv_file} no encontrado. Saltando ingesta.")
        print("  Para probar, primero sube un CSV a través de POST /api/v1/etl/ingest/ciclovias")
        return
    
    # Paso 2: Transformar a Staging
    print("\n2. TRANSFORMACIÓN a Staging")
    print("-" * 80)
    
    response = requests.post(f"{BASE_URL}/etl/staging/transform/{run_id}")
    
    if response.status_code == 200:
        transform_result = response.json()
        print(f"✓ Transformación exitosa")
        print(f"  - Filas procesadas: {transform_result['rows_processed']}")
        print(f"  - Filas transformadas: {transform_result['rows_inserted']}")
        print(f"  - Filas fallidas: {transform_result['rows_failed']}")
    else:
        print(f"✗ Error en transformación: {response.text}")
        return
    
    # Paso 3: Obtener datos de staging
    print("\n3. DATOS DE STAGING (primeros 5)")
    print("-" * 80)
    
    response = requests.get(f"{BASE_URL}/etl/staging", params={"limit": 5})
    
    if response.status_code == 200:
        staging_data = response.json()
        print(f"Total obtenido: {len(staging_data)} registros\n")
        
        for record in staging_data[:3]:
            print(f"ID: {record['id']}")
            print(f"  - Nombre: {record['nombre_normalized']}")
            print(f"  - Tipo: {record['tipo_normalized']}")
            print(f"  - Estado: {record['estado_normalized']}")
            print(f"  - Extensión (km): {record['extension_km_numeric']}")
            print(f"  - ¿Válido?: {record['is_valid']}")
            if record['quality_flags']:
                print(f"  - Flags: {record['quality_flags']}")
            if record['validation_warnings']:
                print(f"  - Warnings: {record['validation_warnings'][:2]}")  # Primeros 2
            print()
    else:
        print(f"✗ Error al obtener datos: {response.text}")
    
    # Paso 4: Obtener reporte de calidad
    print("4. REPORTE DE CALIDAD DE DATOS")
    print("-" * 80)
    
    response = requests.get(f"{BASE_URL}/etl/staging/quality-report/{run_id}")
    
    if response.status_code == 200:
        quality_report = response.json()
        print(f"Run ID: {quality_report['run_id']}")
        print(f"  - Total de registros: {quality_report['total_records']}")
        print(f"  - Válidos: {quality_report['valid_records']}")
        print(f"  - Inválidos: {quality_report['invalid_records']}")
        print(f"  - Tasa de validez: {quality_report['validity_rate']}%")
        
        if quality_report['top_quality_flags']:
            print(f"\n  Top Flags de Calidad:")
            for flag, count in quality_report['top_quality_flags']:
                print(f"    - {flag}: {count} registros")
        
        if quality_report['top_warnings']:
            print(f"\n  Top Warnings:")
            for warning, count in quality_report['top_warnings'][:5]:
                print(f"    - {warning}: {count} registros")
    else:
        print(f"✗ Error al obtener reporte: {response.text}")
    
    # Paso 5: Obtener solo registros válidos
    print("\n5. STAGING (SOLO REGISTROS VÁLIDOS)")
    print("-" * 80)
    
    response = requests.get(f"{BASE_URL}/etl/staging", params={"only_valid": True, "limit": 10})
    
    if response.status_code == 200:
        valid_data = response.json()
        print(f"Registros válidos: {len(valid_data)}")
    else:
        print(f"✗ Error: {response.text}")
    
    print("\n" + "=" * 80)
    print("✓ Ejemplo E2E completado")
    print("=" * 80)


if __name__ == "__main__":
    print("\n📌 Asegúrate de que el contenedor está corriendo:")
    print("   docker compose up -d\n")
    
    try:
        example_workflow()
    except requests.exceptions.ConnectionError:
        print("✗ No se pudo conectar a la API. ¿Está corriendo docker compose up?")
    except Exception as e:
        print(f"✗ Error: {e}")
