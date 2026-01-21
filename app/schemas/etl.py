from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class ETLRunCreate(BaseModel):
    """Schema para crear una corrida ETL."""

    dataset_name: str
    dataset_version: Optional[str] = None
    etl_metadata: Optional[dict[str, Any]] = None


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
    etl_metadata: Optional[dict[str, Any]]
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