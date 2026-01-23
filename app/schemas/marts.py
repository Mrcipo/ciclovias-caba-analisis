"""
Schemas Pydantic para marts analíticos (ETAPA 3).
"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class DimComunaSchema(BaseModel):
    """Schema para dimensión de comunas."""

    comuna_code: str = Field(..., max_length=10)
    comuna_name: str = Field(..., max_length=100)
    is_valid: bool = True

    class Config:
        from_attributes = True


class DimBarrioSchema(BaseModel):
    """Schema para dimensión de barrios."""

    barrio_name: str = Field(..., max_length=100)
    comuna_code: Optional[str] = Field(None, max_length=10)
    is_valid: bool = True

    class Config:
        from_attributes = True


class DimCalleSchema(BaseModel):
    """Schema para dimensión de calles."""

    calle_nombre: str = Field(..., max_length=255)
    tipo_calle: Optional[str] = Field(None, max_length=50)
    sentido: Optional[str] = Field(None, max_length=50)
    cod_sentido: Optional[str] = Field(None, max_length=10)
    lado_ciclo: Optional[str] = Field(None, max_length=10)
    red_transporte_pesado: bool = False

    class Config:
        from_attributes = True


class DimBicisendaTypeSchema(BaseModel):
    """Schema para tipos de bicisenda."""

    type_name: str = Field(..., max_length=100)
    type_code: str = Field(..., max_length=50)
    description: Optional[str] = None
    is_operational: bool = False

    class Config:
        from_attributes = True


class DimCicloObservacionSchema(BaseModel):
    """Schema para observaciones de ciclovías."""

    observation_text: str = Field(..., max_length=500)
    observation_category: Optional[str] = Field(None, max_length=100)
    severity: Optional[str] = Field(None, max_length=20)

    class Config:
        from_attributes = True


class FactCicloviasSegmentsSchema(BaseModel):
    """Schema para tabla de hechos."""

    dim_calle_id: int
    dim_comuna_id: Optional[int] = None
    dim_barrio_id: Optional[int] = None
    dim_bicisenda_type_id: Optional[int] = None
    dim_ciclo_observacion_id: Optional[int] = None
    staging_id: int
    run_id: str
    length_km: Optional[float] = None
    observation_notes: Optional[str] = None
    is_operational: bool = False
    construction_date: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============ VISTAS ANALÍTICAS / MÉTRICAS ============

class MetricaComunaSchema(BaseModel):
    """Métrica: Desigualdad territorial (Pregunta 1)."""

    comuna_code: str
    comuna_name: str
    total_length_km: float
    cantidad_segmentos: int
    promedio_length_km: float
    segmentos_operacionales: int
    tasa_operatividad: float  # %

    class Config:
        from_attributes = True


class MetricaBarrioSchema(BaseModel):
    """Métrica: Barrios con peor acceso (Pregunta 2)."""

    barrio_name: str
    comuna_code: Optional[str]
    cantidad_segmentos: int
    total_length_km: float
    promedio_length_km: float
    segmentos_operacionales: int
    tasa_operatividad: float

    class Config:
        from_attributes = True


class MetricaEstadoRedSchema(BaseModel):
    """Métrica: Estado de la red (Pregunta 3)."""

    bicisenda_type: str
    cantidad_segmentos: int
    total_length_km: float
    tasa_cobertura: float  # % del total

    class Config:
        from_attributes = True


class MetricaContinuidadSchema(BaseModel):
    """Métrica: Continuidad de la red (Pregunta 4)."""

    tramos_cortos_count: int  # <0.5 km
    tramos_medios_count: int  # 0.5-1.5 km
    tramos_largos_count: int  # >1.5 km
    observaciones_interrupcion: int

    class Config:
        from_attributes = True


class MetricaTipoCalle_BicisendaSchema(BaseModel):
    """Métrica: Relación tipo de calle vs ciclovías (Pregunta 5)."""

    tipo_calle: str
    cantidad_segmentos: int
    total_length_km: float
    tasa_cobertura: float  # % del total

    class Config:
        from_attributes = True


class MetricaSentidoRiesgoSchema(BaseModel):
    """Métrica: Sentido de tránsito vs riesgo (Pregunta 6)."""

    sentido: str
    cantidad_segmentos: int
    total_length_km: float
    segmentos_con_tp: int  # transporte pesado
    tasa_conflicto: float

    class Config:
        from_attributes = True


class MetricaLadoCicloSchema(BaseModel):
    """Métrica: Lado de implementación (Pregunta 7)."""

    lado_ciclo: str
    sentido: str
    cantidad_segmentos: int
    total_length_km: float
    tasa_distribucion: float

    class Config:
        from_attributes = True


class MetricaTPIntegracionSchema(BaseModel):
    """Métrica: Integración con transporte pesado (Pregunta 8)."""

    con_transporte_pesado: bool
    cantidad_segmentos: int
    total_length_km: float
    tasa_coexistencia: float

    class Config:
        from_attributes = True


class MetricaEvolucionHistoricaSchema(BaseModel):
    """Métrica: Evolución histórica (Pregunta 9)."""

    anio: int
    cantidad_segmentos_construidos: int
    total_length_km_construidos: float

    class Config:
        from_attributes = True


class MetricaCalleAltaDensidadSchema(BaseModel):
    """Métrica: Calles con alta densidad (Pregunta 10)."""

    calle_nombre: str
    cantidad_segmentos: int
    total_length_km: float
    promedio_length_segmento: float

    class Config:
        from_attributes = True
