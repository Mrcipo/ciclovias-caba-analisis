# Resultados: 10 preguntas -> metrica -> endpoint

Tabla consolidada de preguntas de negocio, metrica principal y endpoint API.

| # | Pregunta | Metrica clave | Endpoint |
|---|----------|---------------|----------|
| 1 | Desigualdad territorial en cobertura | `total_length_km` por comuna | `/analytics/preguntas/1/desigualdad-territorial` |
| 2 | Barrios con peor acceso | `promedio_length_km` por barrio | `/analytics/preguntas/2/barrios-peor-acceso` |
| 3 | Estado de la red | `tasa_operatividad_pct` | `/analytics/preguntas/3/estado-red` |
| 4 | Continuidad / fragmentacion | `pct_longitud` por categoria | `/analytics/preguntas/4/continuidad-red` |
| 5 | Tipo de calle con ciclovias | `pct_distribucion` | `/analytics/preguntas/5/tipo-calle-ciclovias` |
| 6 | Riesgo segun sentido | `tasa_conflicto_con_tp_pct` | `/analytics/preguntas/6/riesgo-sentido` |
| 7 | Distribucion lado izq/der | `pct_distribucion` | `/analytics/preguntas/7/lado-ciclovias` |
| 8 | Integracion con transporte pesado | `pct_segmentos` | `/analytics/preguntas/8/integracion-tp` |
| 9 | Evolucion historica | `total_length_km` por anio | `/analytics/preguntas/9/evolucion-historica` |
| 10 | Calles con mayor densidad | `total_length_km` top calles | `/analytics/preguntas/10/calles-alta-densidad` |

## Campos principales por respuesta (resumen)

1. P1: `cantidad_comunas`, `comunas[]` (total_segmentos, total_length_km, promedio_length_km, segmentos_operativos, tasa_operatividad_pct)
2. P2: `cantidad_barrios`, `barrios[]` (total_segmentos, total_length_km, promedio_length_km)
3. P3: `total_segmentos`, `total_length_km`, `km_operativos`, `tasa_operatividad_pct`, `desglose[]`
4. P4: `categorias[]` (categoria_longitud, cantidad_segmentos, total_length_km, pct_segmentos, pct_longitud)
5. P5: `tipos_calle[]` (tipo_calle, cantidad_segmentos, total_length_km, promedio_length_km, pct_distribucion)
6. P6: `sentidos[]` (sentido, cantidad_segmentos, total_length_km, segmentos_con_tp, tasa_conflicto_con_tp_pct)
7. P7: `total_analizado`, `distribucion[]` (sentido, lado_ciclo, cantidad_segmentos, total_length_km, pct_distribucion)
8. P8: `datos[]` (categoria_integracion, cantidad_segmentos, total_length_km, pct_segmentos, promedio_length_km)
9. P9: `evolucion[]` (anio_construccion, cantidad_segmentos, total_length_km, promedio_length_km, segmentos_operativos)
10. P10: `top_calles[]` (calle_nombre, tipo_calle, cantidad_segmentos, total_length_km, promedio_length_km)

## Ejemplos curl

```bash
curl -s http://localhost:8000/api/v1/analytics/preguntas/3/estado-red | jq .
curl -s http://localhost:8000/api/v1/analytics/preguntas/5/tipo-calle-ciclovias | jq .
curl -s "http://localhost:8000/api/v1/analytics/preguntas/10/calles-alta-densidad?limit=10" | jq .
```

Para mas ejemplos: `API_CONSUMO_GUIA.md`.
