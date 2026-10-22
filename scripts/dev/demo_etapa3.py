"""
ETAPA 3 Demo: Ejemplos de uso de los endpoints analíticos - TODAS LAS 10 PREGUNTAS
"""
from app.db.base import SessionLocal
from sqlalchemy import text

db = SessionLocal()

print("\n" + "="*80)
print("ETAPA 3 — ANÁLISIS DE CICLOVÍAS CABA (10 PREGUNTAS)")
print("="*80)

# Pregunta 1: Desigualdad territorial
print("\n📍 PREGUNTA 1: ¿Todas las comunas tienen la misma cobertura de ciclovías?")
print("-" * 80)
query = """
SELECT comuna_name, total_length_km, tasa_operatividad_pct 
FROM vista_1_desigualdad_territorial 
ORDER BY total_length_km DESC 
LIMIT 5
"""
result = db.execute(text(query))
for row in result:
    print(f"  {row.comuna_name:20} | {row.total_length_km:8.2f} km | Operativa: {row.tasa_operatividad_pct:.1f}%")

# Pregunta 2: Peor acceso
print("\n📍 PREGUNTA 2: ¿Qué barrios tienen menos ciclovías o ciclovías más cortas?")
print("-" * 80)
query = """
SELECT barrio_name, promedio_length_km 
FROM vista_2_barrios_peor_acceso 
ORDER BY promedio_length_km ASC 
LIMIT 5
"""
result = db.execute(text(query))
for row in result:
    print(f"  {row.barrio_name:20} | Promedio: {row.promedio_length_km:.2f} km")

# Pregunta 3: Estado de la red
print("\n📍 PREGUNTA 3: ¿Qué proporción de la red está realmente utilizable?")
print("-" * 80)
query = """
SELECT type_name, total_segmentos, total_length_km 
FROM vista_3_estado_red 
ORDER BY total_length_km DESC
LIMIT 3
"""
result = db.execute(text(query))
for row in result:
    print(f"  {row.type_name:20} | Segmentos: {row.total_segmentos:5} | {row.total_length_km:8.2f} km")

# Pregunta 4: Continuidad
print("\n📍 PREGUNTA 4: ¿La red de ciclovías es continua o fragmentada?")
print("-" * 80)
query = """
SELECT categoria_longitud, cantidad_segmentos, pct_segmentos 
FROM vista_4_continuidad_red
"""
result = db.execute(text(query))
for row in result:
    print(f"  {row.categoria_longitud:25} | {row.cantidad_segmentos:5} segmentos ({row.pct_segmentos}%)")

# Pregunta 5: Tipo de calle
print("\n📍 PREGUNTA 5: ¿Dónde se construyen las ciclovías: calles, avenidas o peatonales?")
print("-" * 80)
query = """
SELECT tipo_calle, cantidad_segmentos, total_length_km 
FROM vista_5_tipo_calle_ciclovias 
ORDER BY cantidad_segmentos DESC
"""
result = db.execute(text(query))
for row in result:
    print(f"  {row.tipo_calle or 'DESCONOCIDO':20} | Segmentos: {row.cantidad_segmentos:5} | {row.total_length_km:8.2f} km")

# Pregunta 6: Riesgo vial
print("\n📍 PREGUNTA 6: ¿Las ciclovías se ubican en calles de doble mano o sentido único?")
print("-" * 80)
query = """
SELECT sentido, cantidad_segmentos, tasa_conflicto_con_tp_pct 
FROM vista_6_riesgo_sentido 
ORDER BY cantidad_segmentos DESC
"""
result = db.execute(text(query))
for row in result:
    print(f"  {row.sentido or 'DESCONOCIDO':20} | Segmentos: {row.cantidad_segmentos:5} | Conflicto TP: {row.tasa_conflicto_con_tp_pct:.1f}%")

# Pregunta 7: Lado de ciclovías
print("\n📍 PREGUNTA 7: ¿Hay un patrón en la ubicación: izquierda o derecha?")
print("-" * 80)
query = """
SELECT sentido, lado_ciclo, cantidad_segmentos, pct_distribucion 
FROM vista_7_lado_ciclovias 
ORDER BY cantidad_segmentos DESC
LIMIT 5
"""
result = db.execute(text(query))
for row in result:
    print(f"  Sentido: {row.sentido or 'DESC':10} | Lado: {row.lado_ciclo or 'DESC':10} | {row.cantidad_segmentos:5} seg ({row.pct_distribucion}%)")

# Pregunta 8: Integración con transporte pesado
print("\n📍 PREGUNTA 8: ¿Las ciclovías conviven con tránsito pesado?")
print("-" * 80)
query = """
SELECT categoria_integracion, cantidad_segmentos, total_length_km, pct_segmentos 
FROM vista_8_integracion_transporte_pesado
"""
result = db.execute(text(query))
for row in result:
    print(f"  {row.categoria_integracion:35} | {row.cantidad_segmentos:5} seg ({row.pct_segmentos}%) | {row.total_length_km:8.2f} km")

# Pregunta 9: Evolución histórica
print("\n📍 PREGUNTA 9: ¿Cuándo se construyó la mayor parte de la red?")
print("-" * 80)
query = """
SELECT anio_construccion, cantidad_segmentos, total_length_km 
FROM vista_9_evolucion_historica
WHERE anio_construccion < 9999
ORDER BY anio_construccion DESC
LIMIT 5
"""
result = db.execute(text(query))
for row in result:
    if row.anio_construccion:
        print(f"  Año {int(row.anio_construccion)}: {row.cantidad_segmentos:5} segmentos | {row.total_length_km:8.2f} km")

# Pregunta 10: Calles con más ciclovías
print("\n📍 PREGUNTA 10: ¿Qué calles concentran más ciclovías? (Top 5)")
print("-" * 80)
query = """
SELECT calle_nombre, cantidad_segmentos, total_length_km 
FROM vista_10_alta_densidad 
LIMIT 5
"""
result = db.execute(text(query))
for row in result:
    print(f"  {row.calle_nombre:30} | Segmentos: {row.cantidad_segmentos:3} | {row.total_length_km:7.2f} km")

# Resumen ejecutivo
print("\n📊 RESUMEN EJECUTIVO")
print("-" * 80)
query = """
SELECT 
    total_segmentos, 
    total_length_km, 
    total_comunas, 
    total_barrios, 
    total_calles,
    tasa_operatividad_pct
FROM vista_resumen_general
"""
result = db.execute(text(query)).fetchone()
print(f"  Total Segmentos:     {result.total_segmentos:,}")
print(f"  Total Kilómetros:    {result.total_length_km:,.2f} km")
print(f"  Comunas Cubiertas:   {result.total_comunas} de 15")
print(f"  Barrios Cubiertos:   {result.total_barrios}")
print(f"  Calles Diferentes:   {result.total_calles}")
print(f"  Tasa Operatividad:   {result.tasa_operatividad_pct:.1f}%")

print("\n" + "="*80)
print("✅ ETAPA 3 completada exitosamente - TODAS LAS 10 PREGUNTAS IMPLEMENTADAS")
print("="*80 + "\n")

db.close()
