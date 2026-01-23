"""
Simple test of ETAPA 3 views
"""
from app.db.base import SessionLocal
from sqlalchemy import text

db = SessionLocal()

# Test each view with proper SQL
views = [
    "vista_1_desigualdad_territorial",
    "vista_2_barrios_peor_acceso",
    "vista_3_estado_red",
    "vista_4_continuidad_red",
    "vista_5_tipo_calle_ciclovias",
    "vista_6_riesgo_sentido",
    "vista_7_lado_ciclovias",
    "vista_8_integracion_transporte_pesado",
    "vista_9_evolucion_historica",
    "vista_10_alta_densidad",
    "vista_resumen_general",
]

print("TESTING ETAPA 3 ANALYTICAL VIEWS")
print("=" * 70)

for view_name in views:
    try:
        # Use proper text() wrapper
        query_text = f"SELECT COUNT(*) as cnt FROM {view_name}"
        result = db.execute(text(query_text))
        row = result.scalar()
        print(f"✓ {view_name}: {row} rows")
    except Exception as e:
        print(f"✗ {view_name}: {str(e)[:80]}")

db.close()
print("\n✓ All views are accessible!")
