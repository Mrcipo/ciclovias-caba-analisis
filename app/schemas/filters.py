"""
Filtros para ETAPA 4 - API REST
Esquemas de parámetros de filtrado y paginación
"""
from typing import Optional, List
from pydantic import BaseModel, Field


class PaginationParams(BaseModel):
    """Parámetros de paginación base."""
    
    limit: int = Field(default=50, ge=1, le=1000, description="Cantidad de items por página")
    offset: int = Field(default=0, ge=0, description="Cantidad de items a saltar")
    
    class Config:
        schema_extra = {
            "example": {
                "limit": 50,
                "offset": 0
            }
        }


class SortParams(BaseModel):
    """Parámetros de ordenamiento."""
    
    order_by: Optional[str] = Field(
        default=None, 
        description="Campo para ordenar (ej: 'total_length_km')"
    )
    order_direction: str = Field(
        default="asc",
        pattern="^(asc|desc)$",
        description="Dirección: 'asc' o 'desc'"
    )


# ============================================================================
# PREGUNTA 1: Filtros de Desigualdad Territorial
# ============================================================================

class Pregunta1Filters(PaginationParams, SortParams):
    """Filtros para Pregunta 1."""
    
    by_comuna_id: Optional[int] = Field(None, description="Filtrar por ID de comuna")
    by_comuna_name: Optional[str] = Field(None, description="Filtrar por nombre de comuna (parcial)")
    min_segmentos: Optional[int] = Field(None, ge=0, description="Mínimo de segmentos")
    min_length_km: Optional[float] = Field(None, ge=0.0, description="Mínima longitud en km")
    
    order_by: Optional[str] = Field(
        default="total_length_km",
        description="Campo para ordenar (total_segmentos, total_length_km, tasa_operatividad_pct)"
    )


# ============================================================================
# PREGUNTA 2: Filtros de Barrios con Peor Acceso
# ============================================================================

class Pregunta2Filters(PaginationParams, SortParams):
    """Filtros para Pregunta 2."""
    
    by_barrio_id: Optional[int] = Field(None, description="Filtrar por ID de barrio")
    by_barrio_name: Optional[str] = Field(None, description="Filtrar por nombre de barrio (parcial)")
    by_comuna_id: Optional[int] = Field(None, description="Filtrar por ID de comuna")
    by_comuna_name: Optional[str] = Field(None, description="Filtrar por nombre de comuna")
    max_promedio_km: Optional[float] = Field(None, ge=0.0, description="Máximo promedio en km")
    
    order_by: Optional[str] = Field(
        default="promedio_length_km",
        description="Campo para ordenar"
    )


# ============================================================================
# PREGUNTA 3: Filtros de Estado de la Red
# ============================================================================

class Pregunta3Filters(PaginationParams, SortParams):
    """Filtros para Pregunta 3."""
    
    by_tipo_bicisenda: Optional[str] = Field(
        None, 
        description="Filtrar por tipo de bicisenda (ciclopista, ciclocarril, senda, etc)"
    )
    by_operativo: Optional[bool] = Field(
        None, 
        description="Filtrar solo operativos (true) o no operativos (false)"
    )
    
    order_by: Optional[str] = Field(
        default="total_length_km",
        description="Campo para ordenar"
    )


# ============================================================================
# PREGUNTA 4: Filtros de Continuidad
# ============================================================================

class Pregunta4Filters(PaginationParams):
    """Filtros para Pregunta 4."""
    
    min_length_km: Optional[float] = Field(None, ge=0.0, description="Mínima longitud")
    max_length_km: Optional[float] = Field(None, ge=0.0, description="Máxima longitud")


# ============================================================================
# PREGUNTA 5: Filtros de Tipo de Calle
# ============================================================================

class Pregunta5Filters(PaginationParams, SortParams):
    """Filtros para Pregunta 5."""
    
    by_tipo_calle: Optional[str] = Field(
        None,
        description="Filtrar por tipo de calle (avenida, calle, etc)"
    )
    
    order_by: Optional[str] = Field(
        default="total_length_km",
        description="Campo para ordenar"
    )


# ============================================================================
# PREGUNTA 6: Filtros de Riesgo por Sentido
# ============================================================================

class Pregunta6Filters(PaginationParams, SortParams):
    """Filtros para Pregunta 6."""
    
    by_sentido: Optional[str] = Field(
        None,
        description="Filtrar por sentido de tránsito"
    )
    by_has_tp: Optional[bool] = Field(
        None,
        description="Filtrar solo con tránsito pesado (true) o sin (false)"
    )
    
    order_by: Optional[str] = Field(
        default="tasa_conflicto_con_tp_pct",
        description="Campo para ordenar"
    )


# ============================================================================
# PREGUNTA 7: Filtros de Lado de Ciclovías
# ============================================================================

class Pregunta7Filters(PaginationParams, SortParams):
    """Filtros para Pregunta 7."""
    
    by_sentido: Optional[str] = Field(None, description="Filtrar por sentido")
    by_lado: Optional[str] = Field(None, description="Filtrar por lado (izquierda, derecha)")
    
    order_by: Optional[str] = Field(
        default="total_length_km",
        description="Campo para ordenar"
    )


# ============================================================================
# PREGUNTA 8: Filtros de Transporte Pesado
# ============================================================================

class Pregunta8Filters(PaginationParams):
    """Filtros para Pregunta 8."""
    
    by_con_tp: Optional[bool] = Field(
        None,
        description="Filtrar solo con TP (true) o sin TP (false)"
    )


# ============================================================================
# PREGUNTA 9: Filtros de Evolución Histórica
# ============================================================================

class Pregunta9Filters(PaginationParams, SortParams):
    """Filtros para Pregunta 9."""
    
    by_anio_inicio: Optional[int] = Field(None, description="Año inicial (mayor o igual)")
    by_anio_fin: Optional[int] = Field(None, description="Año final (menor o igual)")
    
    order_by: Optional[str] = Field(
        default="anio_construccion",
        description="Campo para ordenar"
    )


# ============================================================================
# PREGUNTA 10: Filtros de Alta Densidad
# ============================================================================

class Pregunta10Filters(PaginationParams, SortParams):
    """Filtros para Pregunta 10."""
    
    by_calle_nombre: Optional[str] = Field(None, description="Filtrar por nombre de calle (parcial)")
    by_tipo_calle: Optional[str] = Field(None, description="Filtrar por tipo de calle")
    min_segmentos: Optional[int] = Field(None, ge=0, description="Mínimo de segmentos")
    min_length_km: Optional[float] = Field(None, ge=0.0, description="Mínima longitud total")
    
    order_by: Optional[str] = Field(
        default="cantidad_segmentos",
        description="Campo para ordenar (cantidad_segmentos, total_length_km)"
    )


# ============================================================================
# FILTRO GENÉRICO PARA BÚSQUEDA GLOBAL
# ============================================================================

class GlobalSearchFilters(PaginationParams):
    """Filtros de búsqueda global."""
    
    search: Optional[str] = Field(
        None,
        description="Búsqueda en nombres de comunas, barrios y calles"
    )
    by_comuna_ids: Optional[List[int]] = Field(
        None,
        description="Filtrar por múltiples IDs de comuna (separados por coma)"
    )
    by_barrio_ids: Optional[List[int]] = Field(
        None,
        description="Filtrar por múltiples IDs de barrio"
    )
