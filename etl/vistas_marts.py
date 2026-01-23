"""
SQL views definitions for ETAPA 3 analytical marts.
One view for each of the 10 business questions.
"""

# View 1: Territorial inequality (pregunta 1)
VISTA_1_DESIGUALDAD_TERRITORIAL = """
    CREATE OR REPLACE VIEW vista_1_desigualdad_territorial AS
    SELECT 
        dc.id as comuna_id,
        dc.comuna_code,
        dc.comuna_name,
        COUNT(f.id) as total_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        COALESCE(AVG(f.length_km), 0)::numeric(10,2) as promedio_length_km,
        COALESCE(SUM(CASE WHEN f.is_operational THEN 1 ELSE 0 END), 0) as segmentos_operativos,
        ROUND(
            CASE 
                WHEN COUNT(f.id) = 0 THEN 0
                ELSE (SUM(CASE WHEN f.is_operational THEN 1 ELSE 0 END)::numeric / COUNT(f.id) * 100)
            END, 2
        ) as tasa_operatividad_pct
    FROM dim_comuna dc
    LEFT JOIN fact_ciclovias_segments f ON dc.id = f.dim_comuna_id
    GROUP BY dc.id, dc.comuna_code, dc.comuna_name
    ORDER BY total_length_km DESC;
"""

# View 2: Neighborhoods with worst access (pregunta 2)
VISTA_2_BARRIOS_PEOR_ACCESO = """
    CREATE OR REPLACE VIEW vista_2_barrios_peor_acceso AS
    SELECT 
        db.id as barrio_id,
        db.barrio_name,
        dc.comuna_name,
        COUNT(f.id) as total_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        COALESCE(AVG(f.length_km), 0)::numeric(10,2) as promedio_length_km
    FROM dim_barrio db
    LEFT JOIN fact_ciclovias_segments f ON db.id = f.dim_barrio_id
    LEFT JOIN dim_comuna dc ON db.comuna_code = dc.comuna_code
    GROUP BY db.id, db.barrio_name, dc.comuna_name
    ORDER BY promedio_length_km ASC;
"""

# View 3: Network state by bicisenda type (pregunta 3)
VISTA_3_ESTADO_RED = """
    CREATE OR REPLACE VIEW vista_3_estado_red AS
    SELECT 
        dbt.id as bicisenda_type_id,
        dbt.type_name,
        dbt.type_code,
        dbt.is_operational as esperado_operacional,
        COUNT(f.id) as total_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        COALESCE(SUM(CASE WHEN f.is_operational THEN f.length_km ELSE 0 END), 0)::numeric(10,2) as length_km_operativos,
        COALESCE(SUM(CASE WHEN NOT f.is_operational THEN f.length_km ELSE 0 END), 0)::numeric(10,2) as length_km_no_operativos,
        ROUND(
            CASE 
                WHEN SUM(f.length_km) IS NULL OR SUM(f.length_km) = 0 THEN 0::numeric
                ELSE (COALESCE(SUM(CASE WHEN f.is_operational THEN f.length_km ELSE 0 END), 0)::numeric / SUM(f.length_km)::numeric * 100)
            END, 2
        ) as tasa_operatividad_km_pct
    FROM dim_bicisenda_type dbt
    LEFT JOIN fact_ciclovias_segments f ON dbt.id = f.dim_bicisenda_type_id
    GROUP BY dbt.id, dbt.type_name, dbt.type_code, dbt.is_operational
    ORDER BY total_length_km DESC;
"""

# View 4: Network continuity / fragmentation (pregunta 4)
VISTA_4_CONTINUIDAD_RED = """
    CREATE OR REPLACE VIEW vista_4_continuidad_red AS
    WITH longitud_categorias AS (
        SELECT 
            CASE 
                WHEN f.length_km < 0.5 THEN 'Muy corto (<0.5 km)'
                WHEN f.length_km < 1.5 THEN 'Corto (0.5-1.5 km)'
                ELSE 'Largo (>1.5 km)'
            END as categoria_longitud,
            f.length_km,
            f.id
        FROM fact_ciclovias_segments f
        WHERE f.length_km IS NOT NULL AND f.length_km > 0
    )
    SELECT 
        categoria_longitud,
        COUNT(id) as cantidad_segmentos,
        COALESCE(SUM(length_km), 0)::numeric(10,2) as total_length_km,
        ROUND((COUNT(id)::numeric / SUM(COUNT(id)) OVER ())::numeric * 100, 2) as pct_segmentos,
        ROUND((COALESCE(SUM(length_km), 0)::numeric / NULLIF(SUM(SUM(length_km)) OVER (), 0)::numeric * 100)::numeric, 2) as pct_longitud
    FROM longitud_categorias
    GROUP BY categoria_longitud
    ORDER BY 
        CASE 
            WHEN categoria_longitud = 'Muy corto (<0.5 km)' THEN 1
            WHEN categoria_longitud = 'Corto (0.5-1.5 km)' THEN 2
            ELSE 3
        END;
"""

# View 5: Ciclovias by street type (pregunta 5)
VISTA_5_TIPO_CALLE_CICLOVIAS = """
    CREATE OR REPLACE VIEW vista_5_tipo_calle_ciclovias AS
    SELECT 
        COALESCE(dc.tipo_calle, 'DESCONOCIDO') as tipo_calle,
        COUNT(f.id) as cantidad_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        COALESCE(AVG(f.length_km), 0)::numeric(10,2) as promedio_length_km,
        ROUND(COUNT(f.id)::numeric / SUM(COUNT(f.id)) OVER () * 100, 2) as pct_distribucion
    FROM fact_ciclovias_segments f
    LEFT JOIN dim_calle dc ON f.dim_calle_id = dc.id
    GROUP BY dc.tipo_calle
    ORDER BY total_length_km DESC;
"""

# View 6: Risk by direction (heavy traffic integration) (pregunta 6)
VISTA_6_RIESGO_SENTIDO = """
    CREATE OR REPLACE VIEW vista_6_riesgo_sentido AS
    SELECT 
        COALESCE(dc.sentido, 'DESCONOCIDO') as sentido,
        COALESCE(dc.cod_sentido, 'SIN_COD') as cod_sentido,
        COUNT(f.id) as cantidad_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        COALESCE(SUM(CASE WHEN dc.red_transporte_pesado THEN 1 ELSE 0 END), 0) as segmentos_con_tp,
        ROUND(
            CASE 
                WHEN COUNT(f.id) = 0 THEN 0
                ELSE (COALESCE(SUM(CASE WHEN dc.red_transporte_pesado THEN 1 ELSE 0 END), 0)::numeric / COUNT(f.id) * 100)
            END, 2
        ) as tasa_conflicto_con_tp_pct
    FROM fact_ciclovias_segments f
    LEFT JOIN dim_calle dc ON f.dim_calle_id = dc.id
    GROUP BY dc.sentido, dc.cod_sentido
    ORDER BY cantidad_segmentos DESC;
"""

# View 7: Bike path placement (left/right side distribution) (pregunta 7)
VISTA_7_LADO_CICLOVIAS = """
    CREATE OR REPLACE VIEW vista_7_lado_ciclovias AS
    SELECT 
        COALESCE(dc.sentido, 'DESCONOCIDO') as sentido,
        COALESCE(dc.lado_ciclo, 'DESCONOCIDO') as lado_ciclo,
        COUNT(f.id) as cantidad_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        ROUND(COUNT(f.id)::numeric / SUM(COUNT(f.id)) OVER () * 100, 2) as pct_distribucion
    FROM fact_ciclovias_segments f
    LEFT JOIN dim_calle dc ON f.dim_calle_id = dc.id
    GROUP BY dc.sentido, dc.lado_ciclo
    ORDER BY cantidad_segmentos DESC;
"""

# View 8: Heavy transport integration (pregunta 8)
VISTA_8_INTEGRACION_TRANSPORTE_PESADO = """
    CREATE OR REPLACE VIEW vista_8_integracion_transporte_pesado AS
    SELECT 
        CASE 
            WHEN dc.red_transporte_pesado THEN 'Con red de transporte pesado'
            ELSE 'Sin red de transporte pesado'
        END as categoria_integracion,
        COUNT(f.id) as cantidad_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        ROUND(COUNT(f.id)::numeric / SUM(COUNT(f.id)) OVER () * 100, 2) as pct_segmentos,
        COALESCE(AVG(f.length_km), 0)::numeric(10,2) as promedio_length_km
    FROM fact_ciclovias_segments f
    LEFT JOIN dim_calle dc ON f.dim_calle_id = dc.id
    GROUP BY dc.red_transporte_pesado
    ORDER BY categoria_integracion;
"""

# View 9: Historical evolution (construction year trends) (pregunta 9)
VISTA_9_EVOLUCION_HISTORICA = """
    CREATE OR REPLACE VIEW vista_9_evolucion_historica AS
    SELECT 
        COALESCE(EXTRACT(YEAR FROM f.construction_date)::integer, 9999) as anio_construccion,
        COUNT(f.id) as cantidad_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        COALESCE(AVG(f.length_km), 0)::numeric(10,2) as promedio_length_km,
        COALESCE(SUM(CASE WHEN f.is_operational THEN 1 ELSE 0 END), 0) as segmentos_operativos
    FROM fact_ciclovias_segments f
    GROUP BY EXTRACT(YEAR FROM f.construction_date)
    ORDER BY anio_construccion ASC;
"""

# View 10: High density streets (top streets by number of segments) (pregunta 10)
VISTA_10_ALTA_DENSIDAD = """
    CREATE OR REPLACE VIEW vista_10_alta_densidad AS
    SELECT 
        dc.calle_nombre,
        dc.tipo_calle,
        COUNT(f.id) as cantidad_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        COALESCE(AVG(f.length_km), 0)::numeric(10,2) as promedio_length_km
    FROM fact_ciclovias_segments f
    LEFT JOIN dim_calle dc ON f.dim_calle_id = dc.id
    GROUP BY dc.calle_nombre, dc.tipo_calle
    HAVING COUNT(f.id) > 1
    ORDER BY total_length_km DESC
    LIMIT 50;
"""

# Summary view
VISTA_RESUMEN_GENERAL = """
    CREATE OR REPLACE VIEW vista_resumen_general AS
    SELECT 
        COUNT(DISTINCT f.id) as total_segmentos,
        COALESCE(SUM(f.length_km), 0)::numeric(10,2) as total_length_km,
        COUNT(DISTINCT f.dim_comuna_id) as total_comunas,
        COUNT(DISTINCT f.dim_barrio_id) as total_barrios,
        COUNT(DISTINCT f.dim_calle_id) as total_calles,
        COALESCE(SUM(CASE WHEN f.is_operational THEN 1 ELSE 0 END), 0) as segmentos_operativos,
        ROUND(
            CASE 
                WHEN COUNT(f.id) = 0 THEN 0
                ELSE (COALESCE(SUM(CASE WHEN f.is_operational THEN 1 ELSE 0 END), 0)::numeric / COUNT(f.id) * 100)
            END, 2
        ) as tasa_operatividad_pct,
        COALESCE(SUM(CASE WHEN f.dim_bicisenda_type_id IS NOT NULL THEN 1 ELSE 0 END), 0) as segmentos_con_tipo_bicisenda
    FROM fact_ciclovias_segments f;
"""

# All views as tuples (name, sql) for iteration
ALL_VIEWS = [
    ('vista_1_desigualdad_territorial', VISTA_1_DESIGUALDAD_TERRITORIAL),
    ('vista_2_barrios_peor_acceso', VISTA_2_BARRIOS_PEOR_ACCESO),
    ('vista_3_estado_red', VISTA_3_ESTADO_RED),
    ('vista_4_continuidad_red', VISTA_4_CONTINUIDAD_RED),
    ('vista_5_tipo_calle_ciclovias', VISTA_5_TIPO_CALLE_CICLOVIAS),
    ('vista_6_riesgo_sentido', VISTA_6_RIESGO_SENTIDO),
    ('vista_7_lado_ciclovias', VISTA_7_LADO_CICLOVIAS),
    ('vista_8_integracion_transporte_pesado', VISTA_8_INTEGRACION_TRANSPORTE_PESADO),
    ('vista_9_evolucion_historica', VISTA_9_EVOLUCION_HISTORICA),
    ('vista_10_alta_densidad', VISTA_10_ALTA_DENSIDAD),
    ('vista_resumen_general', VISTA_RESUMEN_GENERAL),
]
