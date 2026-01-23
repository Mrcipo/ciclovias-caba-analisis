"""
Response schemas para ETAPA 4 - API REST
Esquemas mejorados para respuestas HTTP con documentación completa
"""
from datetime import datetime
from typing import Any, List, Optional
from pydantic import BaseModel, Field


# ============================================================================
# PREGUNTA 1: Desigualdad Territorial
# ============================================================================

class ComunaMetricaSchema(BaseModel):
    """Métrica de una comuna específica."""
    
    comuna_id: int
    comuna_code: str = Field(..., description="Código de la comuna")
    comuna_name: str = Field(..., description="Nombre de la comuna")
    total_segmentos: int = Field(..., description="Cantidad de segmentos de ciclovía")
    total_length_km: float = Field(..., description="Longitud total en kilómetros")
    promedio_length_km: float = Field(..., description="Longitud promedio por segmento")
    segmentos_operativos: int = Field(..., description="Segmentos en estado operativo")
    tasa_operatividad_pct: float = Field(..., description="Porcentaje de operatividad")
    
    class Config:
        from_attributes = True
        schema_extra = {
            "example": {
                "comuna_id": 1,
                "comuna_code": "1",
                "comuna_name": "Comuna 1",
                "total_segmentos": 1092,
                "total_length_km": 1705.43,
                "promedio_length_km": 1.56,
                "segmentos_operativos": 0,
                "tasa_operatividad_pct": 0.0
            }
        }


class Pregunta1Response(BaseModel):
    """Respuesta para Pregunta 1: Desigualdad Territorial."""
    
    cantidad_comunas: int = Field(..., description="Cantidad de comunas analizadas")
    comunas: List[ComunaMetricaSchema]
    
    class Config:
        schema_extra = {
            "description": "Análisis de desigualdad territorial de ciclovías por comuna"
        }


# ============================================================================
# PREGUNTA 2: Barrios con Peor Acceso
# ============================================================================

class BarrioMetricaSchema(BaseModel):
    """Métrica de un barrio específico."""
    
    barrio_id: int
    barrio_name: str = Field(..., description="Nombre del barrio")
    comuna_name: Optional[str] = Field(None, description="Nombre de la comuna")
    total_segmentos: int = Field(..., description="Cantidad de segmentos")
    total_length_km: float = Field(..., description="Longitud total en km")
    promedio_length_km: float = Field(..., description="Longitud promedio por segmento")
    
    class Config:
        from_attributes = True


class Pregunta2Response(BaseModel):
    """Respuesta para Pregunta 2: Barrios con Peor Acceso."""
    
    cantidad_barrios: int = Field(..., description="Cantidad de barrios analizados")
    barrios: List[BarrioMetricaSchema]
    ordenamiento: str = Field(default="promedio_length_km ASC", description="Ordenado por promedio ascendente")


# ============================================================================
# PREGUNTA 3: Estado de la Red
# ============================================================================

class EstadoRedDesglozeSchema(BaseModel):
    """Desglose por tipo de bicisenda."""
    
    bicisenda_type_id: int
    type_name: str = Field(..., description="Nombre del tipo de bicisenda")
    type_code: str = Field(..., description="Código del tipo")
    total_segmentos: int
    total_length_km: float
    length_km_operativos: float
    tasa_operatividad_km_pct: float


class Pregunta3Response(BaseModel):
    """Respuesta para Pregunta 3: Estado de la Red."""
    
    total_segmentos: int = Field(..., description="Total de segmentos")
    total_length_km: float = Field(..., description="Total kilómetros")
    km_operativos: float = Field(..., description="Kilómetros en estado operativo")
    tasa_operatividad_pct: float = Field(..., description="Porcentaje operativo")
    desglose: List[EstadoRedDesglozeSchema] = Field(..., description="Desglose por tipo de bicisenda")


# ============================================================================
# PREGUNTA 4: Continuidad de la Red
# ============================================================================

class ContinuidadCategoriaSchema(BaseModel):
    """Categoría de continuidad."""
    
    categoria_longitud: str = Field(..., description="Categoría de longitud de segmentos")
    cantidad_segmentos: int
    total_length_km: float
    pct_segmentos: float = Field(..., description="Porcentaje de segmentos")
    pct_longitud: float = Field(..., description="Porcentaje de longitud total")


class Pregunta4Response(BaseModel):
    """Respuesta para Pregunta 4: Continuidad de la Red."""
    
    analisis: str = Field(default="Análisis de fragmentación de la red", description="Tipo de análisis")
    categorias: List[ContinuidadCategoriaSchema]


# ============================================================================
# PREGUNTA 5: Tipo de Calle
# ============================================================================

class TipoCalleMetricaSchema(BaseModel):
    """Métrica por tipo de calle."""
    
    tipo_calle: str = Field(..., description="Tipo de calle (avenida, calle, etc)")
    cantidad_segmentos: int
    total_length_km: float
    promedio_length_km: float
    pct_distribucion: float = Field(..., description="Porcentaje de la distribución total")


class Pregunta5Response(BaseModel):
    """Respuesta para Pregunta 5: Tipo de Calle y Ciclovías."""
    
    cantidad_tipos: int
    tipos_calle: List[TipoCalleMetricaSchema]


# ============================================================================
# PREGUNTA 6: Riesgo por Sentido
# ============================================================================

class RiesgoSentidoSchema(BaseModel):
    """Riesgo vial por sentido de tránsito."""
    
    sentido: str = Field(..., description="Sentido de tránsito")
    cod_sentido: Optional[str] = Field(None, description="Código del sentido")
    cantidad_segmentos: int
    total_length_km: float
    segmentos_con_tp: int = Field(..., description="Segmentos con tránsito pesado")
    tasa_conflicto_con_tp_pct: float = Field(..., description="% de conflicto con tránsito pesado")


class Pregunta6Response(BaseModel):
    """Respuesta para Pregunta 6: Riesgo vial por Sentido."""
    
    sentidos: List[RiesgoSentidoSchema]


# ============================================================================
# PREGUNTA 7: Lado de Ciclovías
# ============================================================================

class LadoCicloSchema(BaseModel):
    """Distribución por lado de implementación."""
    
    sentido: str = Field(..., description="Sentido de tránsito")
    lado_ciclo: str = Field(..., description="Lado de la ciclovía (izquierda, derecha)")
    cantidad_segmentos: int
    total_length_km: float
    pct_distribucion: float


class Pregunta7Response(BaseModel):
    """Respuesta para Pregunta 7: Lado de Ciclovías."""
    
    total_analizado: int
    distribucion: List[LadoCicloSchema]


# ============================================================================
# PREGUNTA 8: Integración Transporte Pesado
# ============================================================================

class IntegracionTPSchema(BaseModel):
    """Integración con transporte pesado."""
    
    categoria_integracion: str = Field(..., description="Con/Sin TP")
    cantidad_segmentos: int
    total_length_km: float
    pct_segmentos: float
    promedio_length_km: float


class Pregunta8Response(BaseModel):
    """Respuesta para Pregunta 8: Integración con Transporte Pesado."""
    
    resumen: str = Field(default="Coexistencia de ciclovías con tránsito pesado")
    datos: List[IntegracionTPSchema]


# ============================================================================
# PREGUNTA 9: Evolución Histórica
# ============================================================================

class EvolucionHistoricaSchema(BaseModel):
    """Evolución histórica por año."""
    
    anio_construccion: Optional[int] = Field(None, description="Año de construcción")
    cantidad_segmentos: int
    total_length_km: float
    promedio_length_km: float
    segmentos_operativos: int


class Pregunta9Response(BaseModel):
    """Respuesta para Pregunta 9: Evolución Histórica."""
    
    evolucion: List[EvolucionHistoricaSchema]
    observacion: str = Field(default="Tendencia de construcción a lo largo del tiempo")


# ============================================================================
# PREGUNTA 10: Calles con Alta Densidad
# ============================================================================

class CalleDensidadSchema(BaseModel):
    """Calle con alta densidad de ciclovías."""
    
    calle_nombre: str = Field(..., description="Nombre de la calle")
    tipo_calle: Optional[str] = Field(None, description="Tipo de calle")
    cantidad_segmentos: int = Field(..., description="Cantidad de segmentos en la calle")
    total_length_km: float
    promedio_length_km: float


class Pregunta10Response(BaseModel):
    """Respuesta para Pregunta 10: Calles con Alta Densidad."""
    
    cantidad_calles: int = Field(..., description="Cantidad de calles analizadas")
    top_calles: List[CalleDensidadSchema]
    criterio: str = Field(default="Calles con múltiples segmentos de ciclovía")


# ============================================================================
# RESUMEN EJECUTIVO
# ============================================================================

class ResumenEjecutivoSchema(BaseModel):
    """Resumen ejecutivo de toda la red."""
    
    total_segmentos: int = Field(..., description="Total de segmentos de ciclovía")
    total_km: float = Field(..., description="Total de kilómetros")
    total_comunas: int = Field(..., description="Comunas cubiertas")
    total_barrios: int = Field(..., description="Barrios cubiertos")
    total_calles: int = Field(..., description="Calles diferentes")
    segmentos_operacionales: int = Field(..., description="Segmentos operativos")
    tasa_operatividad_pct: float = Field(..., description="Tasa de operatividad %")
    
    class Config:
        schema_extra = {
            "example": {
                "total_segmentos": 8292,
                "total_km": 12974.58,
                "total_comunas": 15,
                "total_barrios": 46,
                "total_calles": 290,
                "segmentos_operacionales": 0,
                "tasa_operatividad_pct": 0.0
            }
        }


# ============================================================================
# RESPUESTA PAGINADA GENÉRICA
# ============================================================================

class PaginationMetaSchema(BaseModel):
    """Metadatos de paginación."""
    
    total_items: int = Field(..., description="Total de items")
    page: int = Field(..., description="Página actual")
    limit: int = Field(..., description="Items por página")
    total_pages: int = Field(..., description="Total de páginas")
    has_next: bool = Field(..., description="Hay siguiente página")
    has_prev: bool = Field(..., description="Hay página anterior")


class PaginatedResponse(BaseModel):
    """Respuesta paginada genérica."""
    
    data: List[Any] = Field(..., description="Datos")
    pagination: PaginationMetaSchema
    
    class Config:
        schema_extra = {
            "description": "Respuesta paginada estándar para listados"
        }


# ============================================================================
# RESPUESTA DE ERROR
# ============================================================================

class ErrorSchema(BaseModel):
    """Esquema de error."""
    
    error: str = Field(..., description="Mensaje de error")
    status_code: int = Field(..., description="Código HTTP")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        schema_extra = {
            "example": {
                "error": "Resource not found",
                "status_code": 404,
                "timestamp": "2026-01-22T15:30:00"
            }
        }
