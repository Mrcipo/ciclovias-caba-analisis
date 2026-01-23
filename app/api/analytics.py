"""
Endpoints API para análisis y métricas (ETAPA 3).
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.base import get_db

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/preguntas/1/desigualdad-territorial")
def pregunta_1_desigualdad_territorial(
    limit: int = 100, skip: int = 0, db: Session = Depends(get_db)
) -> List[dict]:
    """
    Pregunta 1: Desigualdad territorial de ciclovías por comuna
    
    ¿Todas las comunas tienen la misma cobertura de ciclovías?
    """
    try:
        query = """
            SELECT 
                comuna_code,
                comuna_name,
                cantidad_segmentos,
                total_length_km,
                promedio_length_km,
                segmentos_operacionales,
                tasa_operatividad_pct
            FROM vista_1_desigualdad_territorial
            ORDER BY total_length_km DESC
            LIMIT :limit OFFSET :skip
        """
        result = db.execute(text(query), {"limit": limit, "skip": skip})
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/2/barrios-peor-acceso")
def pregunta_2_barrios_peor_acceso(
    limit: int = 100, skip: int = 0, db: Session = Depends(get_db)
) -> List[dict]:
    """
    Pregunta 2: Barrios con peor acceso a infraestructura ciclista
    
    ¿Qué barrios tienen menos ciclovías o ciclovías más cortas?
    """
    try:
        query = """
            SELECT 
                barrio_name,
                comuna_code,
                cantidad_segmentos,
                total_length_km,
                promedio_length_km,
                segmentos_operacionales,
                tasa_operatividad_pct
            FROM vista_2_barrios_peor_acceso
            ORDER BY promedio_length_km ASC
            LIMIT :limit OFFSET :skip
        """
        result = db.execute(text(query), {"limit": limit, "skip": skip})
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/3/estado-red")
def pregunta_3_estado_red(db: Session = Depends(get_db)) -> dict:
    """
    Pregunta 3: Estado de la red ciclista (operativa vs problemática)
    
    ¿Qué proporción de la red está realmente utilizable?
    """
    try:
        query = """
            SELECT 
                bicisenda_type,
                cantidad_segmentos,
                total_length_km,
                tasa_cobertura_pct,
                segmentos_operacionales
            FROM vista_3_estado_red
            ORDER BY cantidad_segmentos DESC
        """
        result = db.execute(text(query))
        rows = result.fetchall()
        
        total_km = sum(row.total_length_km for row in rows if row.total_length_km)
        total_segmentos = sum(row.cantidad_segmentos for row in rows if row.cantidad_segmentos)
        operacionales_km = sum(
            row.total_length_km for row in rows 
            if row.total_length_km and "Operativa" in str(row.bicisenda_type)
        )
        
        return {
            "total_segmentos": total_segmentos,
            "total_km": round(total_km, 2),
            "km_operativos": round(operacionales_km, 2),
            "tasa_operatividad_pct": round(
                100 * operacionales_km / total_km if total_km > 0 else 0, 2
            ),
            "desglose": [dict(row._mapping) for row in rows],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/4/continuidad-red")
def pregunta_4_continuidad_red(db: Session = Depends(get_db)) -> dict:
    """
    Pregunta 4: Continuidad de la red ciclista
    
    ¿La red de ciclovías es continua o fragmentada?
    """
    try:
        query = """
            SELECT 
                tramos_cortos_lt05km,
                tramos_medios_05_15km,
                tramos_largos_gte15km,
                observaciones_interrupcion,
                total_segmentos,
                pct_tramos_cortos
            FROM vista_4_continuidad_red
        """
        result = db.execute(text(query))
        row = result.fetchone()
        
        if row:
            return dict(row._mapping)
        else:
            return {"error": "No data"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/5/tipo-calle-ciclovias")
def pregunta_5_tipo_calle(
    limit: int = 100, skip: int = 0, db: Session = Depends(get_db)
) -> List[dict]:
    """
    Pregunta 5: Relación entre tipo de calle y presencia de ciclovías
    
    ¿Dónde se construyen las ciclovías: calles, avenidas o peatonales?
    """
    try:
        query = """
            SELECT 
                tipo_calle,
                cantidad_segmentos,
                total_length_km,
                tasa_cobertura_pct
            FROM vista_5_tipo_calle_ciclovias
            ORDER BY cantidad_segmentos DESC
            LIMIT :limit OFFSET :skip
        """
        result = db.execute(text(query), {"limit": limit, "skip": skip})
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/6/riesgo-sentido")
def pregunta_6_riesgo_sentido(
    limit: int = 100, skip: int = 0, db: Session = Depends(get_db)
) -> List[dict]:
    """
    Pregunta 6: Riesgo vial potencial según sentido de tránsito
    
    ¿Las ciclovías se ubican en calles de doble mano o sentido único?
    """
    try:
        query = """
            SELECT 
                sentido,
                cantidad_segmentos,
                total_length_km,
                segmentos_con_tp,
                tasa_conflicto_con_tp_pct
            FROM vista_6_riesgo_sentido
            ORDER BY cantidad_segmentos DESC
            LIMIT :limit OFFSET :skip
        """
        result = db.execute(text(query), {"limit": limit, "skip": skip})
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/7/lado-ciclovias")
def pregunta_7_lado_ciclovias(
    limit: int = 100, skip: int = 0, db: Session = Depends(get_db)
) -> List[dict]:
    """
    Pregunta 7: Lado de implementación de ciclovías
    
    ¿Hay un patrón en la ubicación: izquierda o derecha?
    """
    try:
        query = """
            SELECT 
                lado_ciclo,
                sentido,
                cantidad_segmentos,
                total_length_km,
                tasa_distribucion_pct
            FROM vista_7_lado_ciclovias
            ORDER BY cantidad_segmentos DESC
            LIMIT :limit OFFSET :skip
        """
        result = db.execute(text(query), {"limit": limit, "skip": skip})
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/8/integracion-tp")
def pregunta_8_integracion_tp(db: Session = Depends(get_db)) -> dict:
    """
    Pregunta 8: Integración con red de tránsito pesado
    
    ¿Las ciclovías conviven con tránsito pesado?
    """
    try:
        query = """
            SELECT 
                integracion_tp,
                cantidad_segmentos,
                total_length_km,
                tasa_coexistencia_pct
            FROM vista_8_integracion_transporte_pesado
        """
        result = db.execute(text(query))
        rows = result.fetchall()
        return {"datos": [dict(row._mapping) for row in rows]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/9/evolucion-historica")
def pregunta_9_evolucion_historica(
    limit: int = 50, db: Session = Depends(get_db)
) -> List[dict]:
    """
    Pregunta 9: Evolución histórica de la red ciclista
    
    ¿Cuándo se construyó la mayor parte de la red?
    """
    try:
        query = """
            SELECT 
                anio,
                cantidad_segmentos_construidos,
                total_length_km_construidos
            FROM vista_9_evolucion_historica
            ORDER BY anio DESC
            LIMIT :limit
        """
        result = db.execute(text(query), {"limit": limit})
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/10/calles-alta-densidad")
def pregunta_10_calles_alta_densidad(
    limit: int = 100, skip: int = 0, db: Session = Depends(get_db)
) -> List[dict]:
    """
    Pregunta 10: Calles con alta densidad de infraestructura ciclista
    
    ¿Qué calles concentran más ciclovías?
    """
    try:
        query = """
            SELECT 
                calle_nombre,
                cantidad_segmentos,
                total_length_km,
                promedio_length_segmento
            FROM vista_10_alta_densidad
            ORDER BY total_length_km DESC
            LIMIT :limit OFFSET :skip
        """
        result = db.execute(text(query), {"limit": limit, "skip": skip})
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/resumen")
def resumen_ejecutivo(db: Session = Depends(get_db)) -> dict:
    """
    Resumen ejecutivo con todas las métricas clave.
    """
    try:
        queries = {
            "total_segmentos": "SELECT COUNT(*) as valor FROM fact_ciclovias_segments;",
            "total_km": "SELECT COALESCE(SUM(length_km), 0) as valor FROM fact_ciclovias_segments;",
            "comunas": "SELECT COUNT(DISTINCT dim_comuna_id) as valor FROM fact_ciclovias_segments;",
            "barrios": "SELECT COUNT(DISTINCT dim_barrio_id) as valor FROM fact_ciclovias_segments;",
            "calles": "SELECT COUNT(DISTINCT dim_calle_id) as valor FROM fact_ciclovias_segments;",
            "operacionales": "SELECT COUNT(*) as valor FROM fact_ciclovias_segments WHERE is_operational = true;",
        }
        
        results = {}
        for key, query in queries.items():
            result = db.execute(text(query))
            row = result.fetchone()
            results[key] = row.valor if row else 0
        
        results["tasa_operatividad_pct"] = round(
            100 * results["operacionales"] / results["total_segmentos"]
            if results["total_segmentos"] > 0 else 0,
            2
        )
        results["total_km"] = round(results["total_km"], 2)
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
