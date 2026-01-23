from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class ETLRunCreate(BaseModel):
    """Schema para crear una corrida ETL."""

    dataset_name: str
    dataset_version: Optional[str] = None
    extra_info: Optional[dict[str, Any]] = None  # Renombrado de 'metadata'


class ETLRunResponse(BaseModel):
    """Schema de respuesta de corrida ETL."""

    id: int
    run_id: str
    dataset_name: str
    dataset_version: Optional[str]
    status: str
    rows_processed: int
    rows_inserted: int
    rows_failed: int
    errors: Optional[dict[str, Any]]
    extra_info: Optional[dict[str, Any]]  # Renombrado de 'metadata'
    started_at: datetime
    finished_at: Optional[datetime]

    class Config:
        from_attributes = True


class IngestResponse(BaseModel):
    """Respuesta de ingesta de datos."""

    run_id: str
    status: str
    message: str
    rows_processed: int
    rows_inserted: int
    rows_failed: int
    errors: Optional[list[dict[str, Any]]] = None
    started_at: datetime
    finished_at: Optional[datetime]


class RawCicloviaSchema(BaseModel):
    """Schema de validación para datos de ciclovías."""

    tipo: Optional[str] = Field(None, max_length=100)
    nombre: Optional[str] = Field(None, max_length=255)
    estado: Optional[str] = Field(None, max_length=50)
    extension_km: Optional[str] = Field(None, max_length=50)
    comuna: Optional[str] = Field(None, max_length=10)
    barrio: Optional[str] = Field(None, max_length=100)
    ubicacion: Optional[str] = None
    geometry: Optional[str] = None

    class Config:
        from_attributes = True


class StagingCicloviaSchema(BaseModel):
    """Schema de validación para datos de staging."""

    raw_id: int
    run_id: str
    tipo_normalized: Optional[str] = Field(None, max_length=100)
    nombre_normalized: Optional[str] = Field(None, max_length=255)
    estado_normalized: Optional[str] = Field(None, max_length=50)
    extension_km_numeric: Optional[float] = None
    comuna_code: Optional[str] = Field(None, max_length=10)
    barrio_normalized: Optional[str] = Field(None, max_length=100)
    ubicacion_normalized: Optional[str] = None
    geometry: Optional[str] = None
    quality_flags: Optional[dict[str, Any]] = None
    validation_warnings: Optional[list[str]] = None
    is_valid: bool = True

    class Config:
        from_attributes = True


class StagingCicloviaResponse(BaseModel):
    """Respuesta de lectura de datos staging."""

    id: int
    raw_id: int
    run_id: str
    tipo_normalized: Optional[str]
    nombre_normalized: Optional[str]
    estado_normalized: Optional[str]
    extension_km_numeric: Optional[float]
    is_valid: bool
    quality_flags: Optional[dict[str, Any]]
    validation_warnings: Optional[list[str]]
    transformed_at: datetime

    class Config:
        from_attributes = True


class CategoryCatalogSchema(BaseModel):
    """Schema para catálogo de categorías."""

    category_type: str
    category_value: str
    normalized_value: str
    version: int = 1
    is_active: bool = True
    notes: Optional[str] = None

    class Config:
        from_attributes = True