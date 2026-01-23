"""
Endpoints API para análisis y métricas - ETAPA 4 (DRF-like)

Versión mejorada con:
- Serializers (Pydantic schemas)
- Filtros avanzados  
- Paginación estándar
- Documentación OpenAPI/Swagger
- Respuestas consistentes
"""
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.schemas import api_responses

router = APIRouter(prefix="/analytics", tags=["Analytics (v1)"])


# ============================================================================
# PREGUNTA 1: Desigualdad Territorial
# ============================================================================

@router.get(
    "/preguntas/1/desigualdad-territorial",
    response_model=api_responses.Pregunta1Response,
    summary="Desigualdad territorial de ciclovías",
    tags=["Preguntas", "Territorio"]
)
def pregunta_1_desigualdad_territorial(
    by_comuna_id: Optional[int] = Query(None, description="Filtrar por ID de comuna"),
    by_comuna_name: Optional[str] = Query(None, description="Filtrar por nombre de comuna"),
    limit: int = Query(50, ge=1, le=1000, description="Cantidad de registros"),
    offset: int = Query(0, ge=0, description="Desplazamiento"),
    order_by: str = Query(
        "total_length_km",
        pattern="^(total_segmentos|total_length_km|tasa_operatividad_pct)$"
    ),
    order_direction: str = Query("desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db)
) -> api_responses.Pregunta1Response:
    """
    Pregunta 1: ¿Todas las comunas tienen la misma cobertura de ciclovías?
    
    Análisis de desigualdad territorial mostrando distribución de ciclovías
    por comuna. Permite identificar áreas con mayor/menor cobertura.
    """
    try:
        where_clauses = []
        params = {"limit": limit, "offset": offset}
        
        if by_comuna_id:
            where_clauses.append("comuna_id = :comuna_id")
            params["comuna_id"] = by_comuna_id
        
        if by_comuna_name:
            where_clauses.append("LOWER(comuna_name) LIKE LOWER(:comuna_name)")
            params["comuna_name"] = f"%{by_comuna_name}%"
        
        where_clause = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""
        
        query = f"""
            SELECT 
                comuna_id,
                comuna_code,
                comuna_name,
                total_segmentos,
                total_length_km,
                promedio_length_km,
                segmentos_operativos,
                tasa_operatividad_pct
            FROM vista_1_desigualdad_territorial
            {where_clause}
            ORDER BY {order_by} {order_direction.upper()}
            LIMIT :limit OFFSET :offset
        """
        
        result = db.execute(text(query), params)
        rows = result.fetchall()
        
        comunas = [
            api_responses.ComunaMetricaSchema(
                comuna_id=int(row.comuna_id),
                comuna_code=str(row.comuna_code),
                comuna_name=row.comuna_name,
                total_segmentos=int(row.total_segmentos),
                total_length_km=float(row.total_length_km),
                promedio_length_km=float(row.promedio_length_km),
                segmentos_operativos=int(row.segmentos_operativos),
                tasa_operatividad_pct=float(row.tasa_operatividad_pct)
            )
            for row in rows
        ]
        
        return api_responses.Pregunta1Response(
            cantidad_comunas=len(comunas),
            comunas=comunas
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


# ============================================================================
# PREGUNTA 2: Barrios con Peor Acceso
# ============================================================================

@router.get(
    "/preguntas/2/barrios-peor-acceso",
    response_model=api_responses.Pregunta2Response,
    summary="Barrios con peor acceso a ciclovías",
    tags=["Preguntas", "Territorio"]
)
def pregunta_2_barrios_peor_acceso(
    by_barrio_id: Optional[int] = Query(None),
    by_barrio_name: Optional[str] = Query(None),
    by_comuna_id: Optional[int] = Query(None),
    limit: int = Query(50, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
) -> api_responses.Pregunta2Response:
    """
    Pregunta 2: ¿Qué barrios tienen menos ciclovías o ciclovías más cortas?
    
    Identificación de barrios con peor acceso a infraestructura ciclista.
    """
    try:
        where_clauses = []
        params = {"limit": limit, "offset": offset}
        
        if by_barrio_id:
            where_clauses.append("barrio_id = :barrio_id")
            params["barrio_id"] = by_barrio_id
        
        if by_barrio_name:
            where_clauses.append("LOWER(barrio_name) LIKE LOWER(:barrio_name)")
            params["barrio_name"] = f"%{by_barrio_name}%"
        
        if by_comuna_id:
            where_clauses.append("comuna_id = :comuna_id")
            params["comuna_id"] = by_comuna_id
        
        where_clause = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""
        
        query = f"""
            SELECT 
                barrio_id,
                barrio_name,
                COALESCE(comuna_name, 'Unknown') as comuna_name,
                total_segmentos,
                total_length_km,
                promedio_length_km
            FROM vista_2_barrios_peor_acceso
            {where_clause}
            ORDER BY promedio_length_km ASC
            LIMIT :limit OFFSET :offset
        """
        
        result = db.execute(text(query), params)
        rows = result.fetchall()
        
        barrios = [
            api_responses.BarrioMetricaSchema(
                barrio_id=int(row.barrio_id),
                barrio_name=row.barrio_name,
                comuna_name=row.comuna_name,
                total_segmentos=int(row.total_segmentos),
                total_length_km=float(row.total_length_km),
                promedio_length_km=float(row.promedio_length_km)
            )
            for row in rows
        ]
        
        return api_responses.Pregunta2Response(
            cantidad_barrios=len(barrios),
            barrios=barrios,
            ordenamiento="promedio_length_km ASC"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


# ============================================================================
# PREGUNTA 3: Estado de la Red
# ============================================================================

@router.get(
    "/preguntas/3/estado-red",
    response_model=api_responses.Pregunta3Response,
    summary="Estado de la red ciclista",
    tags=["Preguntas", "Estado"]
)
def pregunta_3_estado_red(
    by_tipo_bicisenda: Optional[str] = Query(None, description="Filtrar por tipo"),
    db: Session = Depends(get_db)
) -> api_responses.Pregunta3Response:
    """
    Pregunta 3: ¿Qué proporción de la red está realmente utilizable?
    
    Desglose del estado de la red por tipo de bicisenda.
    """
    try:
        where_clause = ""
        params = {}
        
        if by_tipo_bicisenda:
            where_clause = "WHERE LOWER(type_name) LIKE LOWER(:tipo)"
            params["tipo"] = f"%{by_tipo_bicisenda}%"
        
        query = f"""
            SELECT 
                bicisenda_type_id,
                type_name,
                type_code,
                total_segmentos,
                total_length_km,
                length_km_operativos,
                tasa_operatividad_km_pct
            FROM vista_3_estado_red
            {where_clause}
            ORDER BY total_segmentos DESC
        """
        
        result = db.execute(text(query), params)
        rows = result.fetchall()
        
        total_km = sum(float(row.total_length_km) for row in rows if row.total_length_km)
        total_segmentos = sum(int(row.total_segmentos) for row in rows if row.total_segmentos)
        operacionales_km = sum(
            float(row.length_km_operativos) for row in rows 
            if row.length_km_operativos
        )
        
        desglose = [
            api_responses.EstadoRedDesglozeSchema(
                bicisenda_type_id=int(row.bicisenda_type_id),
                type_name=row.type_name,
                type_code=row.type_code,
                total_segmentos=int(row.total_segmentos),
                total_length_km=round(float(row.total_length_km), 2),
                length_km_operativos=round(float(row.length_km_operativos), 2),
                tasa_operatividad_km_pct=float(row.tasa_operatividad_km_pct)
            )
            for row in rows
        ]
        
        return api_responses.Pregunta3Response(
            total_segmentos=total_segmentos,
            total_length_km=round(total_km, 2),
            km_operativos=round(operacionales_km, 2),
            tasa_operatividad_pct=round(
                100 * operacionales_km / total_km if total_km > 0 else 0, 2
            ),
            desglose=desglose
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


# ============================================================================
# PREGUNTA 4-10: ENDPOINTS SIMPLES
# ============================================================================

@router.get("/preguntas/4/continuidad-red", response_model=api_responses.Pregunta4Response)
def pregunta_4_continuidad_red(db: Session = Depends(get_db)) -> api_responses.Pregunta4Response:
    """Pregunta 4: ¿La red de ciclovías es continua o fragmentada?"""
    try:
        query = "SELECT * FROM vista_4_continuidad_red"
        result = db.execute(text(query))
        rows = result.fetchall()
        
        categorias = [
            api_responses.ContinuidadCategoriaSchema(**dict(row._mapping))
            for row in rows
        ]
        return api_responses.Pregunta4Response(categorias=categorias)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/5/tipo-calle-ciclovias", response_model=api_responses.Pregunta5Response)
def pregunta_5_tipo_calle(limit: int = Query(50, ge=1, le=1000), db: Session = Depends(get_db)) -> api_responses.Pregunta5Response:
    """Pregunta 5: ¿Dónde se construyen las ciclovías?"""
    try:
        query = f"SELECT * FROM vista_5_tipo_calle_ciclovias LIMIT {limit}"
        result = db.execute(text(query))
        rows = result.fetchall()
        
        tipos = [
            api_responses.TipoCalleMetricaSchema(**dict(row._mapping))
            for row in rows
        ]
        return api_responses.Pregunta5Response(cantidad_tipos=len(tipos), tipos_calle=tipos)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/6/riesgo-sentido", response_model=api_responses.Pregunta6Response)
def pregunta_6_riesgo_sentido(db: Session = Depends(get_db)) -> api_responses.Pregunta6Response:
    """Pregunta 6: ¿Las ciclovías se ubican en calles de doble mano o sentido único?"""
    try:
        query = "SELECT * FROM vista_6_riesgo_sentido"
        result = db.execute(text(query))
        rows = result.fetchall()
        
        sentidos = [
            api_responses.RiesgoSentidoSchema(**dict(row._mapping))
            for row in rows
        ]
        return api_responses.Pregunta6Response(sentidos=sentidos)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/7/lado-ciclovias", response_model=api_responses.Pregunta7Response)
def pregunta_7_lado_ciclovias(db: Session = Depends(get_db)) -> api_responses.Pregunta7Response:
    """Pregunta 7: ¿Hay un patrón en la ubicación: izquierda o derecha?"""
    try:
        query = "SELECT * FROM vista_7_lado_ciclovias"
        result = db.execute(text(query))
        rows = result.fetchall()
        
        distribucion = [
            api_responses.LadoCicloSchema(**dict(row._mapping))
            for row in rows
        ]
        return api_responses.Pregunta7Response(
            total_analizado=sum(d.cantidad_segmentos for d in distribucion),
            distribucion=distribucion
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/8/integracion-tp", response_model=api_responses.Pregunta8Response)
def pregunta_8_integracion_tp(db: Session = Depends(get_db)) -> api_responses.Pregunta8Response:
    """Pregunta 8: ¿Las ciclovías conviven con tránsito pesado?"""
    try:
        query = "SELECT * FROM vista_8_integracion_transporte_pesado"
        result = db.execute(text(query))
        rows = result.fetchall()
        
        datos = [
            api_responses.IntegracionTPSchema(**dict(row._mapping))
            for row in rows
        ]
        return api_responses.Pregunta8Response(datos=datos)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/9/evolucion-historica", response_model=api_responses.Pregunta9Response)
def pregunta_9_evolucion_historica(db: Session = Depends(get_db)) -> api_responses.Pregunta9Response:
    """Pregunta 9: ¿Cuándo se construyó la mayor parte de la red?"""
    try:
        query = "SELECT * FROM vista_9_evolucion_historica ORDER BY anio_construccion DESC"
        result = db.execute(text(query))
        rows = result.fetchall()
        
        evolucion = [
            api_responses.EvolucionHistoricaSchema(**dict(row._mapping))
            for row in rows
        ]
        return api_responses.Pregunta9Response(evolucion=evolucion)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/preguntas/10/calles-alta-densidad", response_model=api_responses.Pregunta10Response)
def pregunta_10_calles_alta_densidad(limit: int = Query(50, ge=1, le=1000), db: Session = Depends(get_db)) -> api_responses.Pregunta10Response:
    """Pregunta 10: ¿Qué calles concentran más ciclovías?"""
    try:
        query = f"SELECT * FROM vista_10_alta_densidad LIMIT {limit}"
        result = db.execute(text(query))
        rows = result.fetchall()
        
        top_calles = [
            api_responses.CalleDensidadSchema(**dict(row._mapping))
            for row in rows
        ]
        return api_responses.Pregunta10Response(cantidad_calles=len(top_calles), top_calles=top_calles)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


# ============================================================================
# RESUMEN EJECUTIVO
# ============================================================================

@router.get("/resumen", response_model=api_responses.ResumenEjecutivoSchema)
def resumen_ejecutivo(db: Session = Depends(get_db)) -> api_responses.ResumenEjecutivoSchema:
    """Resumen ejecutivo con todas las métricas clave de la red ciclista."""
    try:
        query = """
            SELECT 
                COUNT(*) as total_segmentos,
                COALESCE(SUM(length_km), 0) as total_km,
                COUNT(DISTINCT dim_comuna_id) as total_comunas,
                COUNT(DISTINCT dim_barrio_id) as total_barrios,
                COUNT(DISTINCT dim_calle_id) as total_calles,
                COALESCE(SUM(CASE WHEN is_operational = true THEN 1 ELSE 0 END), 0) as operacionales
            FROM fact_ciclovias_segments
        """
        
        result = db.execute(text(query))
        row = result.fetchone()
        
        if row:
            total_seg = int(row.total_segmentos)
            operacionales = int(row.operacionales)
            
            return api_responses.ResumenEjecutivoSchema(
                total_segmentos=total_seg,
                total_km=round(float(row.total_km), 2),
                total_comunas=int(row.total_comunas),
                total_barrios=int(row.total_barrios),
                total_calles=int(row.total_calles),
                segmentos_operacionales=operacionales,
                tasa_operatividad_pct=round(
                    100 * operacionales / total_seg if total_seg > 0 else 0, 2
                )
            )
        else:
            raise HTTPException(status_code=500, detail="No data available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
