from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.sql import func

from app.db.base import Base


class CategoryCatalog(Base):
    """Catálogo versionado de categorías de ciclovías."""

    __tablename__ = "category_catalog"

    id = Column(Integer, primary_key=True, index=True)
    category_type = Column(String(50), nullable=False)  # ej: "estado", "tipo"
    category_value = Column(String(100), nullable=False)
    normalized_value = Column(String(100), nullable=False)  # valor estandarizado
    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    def __repr__(self) -> str:
        return f"<CategoryCatalog(type={self.category_type}, value={self.category_value})>"


class ETLRun(Base):
    """Tabla de auditoría de corridas ETL."""

    __tablename__ = "etl_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(50), unique=True, nullable=False, index=True)
    dataset_name = Column(String(100), nullable=False)
    dataset_version = Column(String(50), nullable=True)
    status = Column(String(20), nullable=False)  # running, success, failed
    rows_processed = Column(Integer, default=0)
    rows_inserted = Column(Integer, default=0)
    rows_failed = Column(Integer, default=0)
    errors = Column(JSON, nullable=True)
    extra_info = Column(JSON, nullable=True)  # Renombrado de 'metadata'
    started_at = Column(DateTime, nullable=False, default=func.now())
    finished_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<ETLRun(run_id={self.run_id}, status={self.status})>"


class RawCiclovias(Base):
    """Tabla raw de datos de ciclovías sin transformar."""

    __tablename__ = "raw_ciclovias"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(50), nullable=False, index=True)

    # Campos del CSV (nombres normalizados)
    tipo = Column(String(100), nullable=True)
    nombre = Column(String(255), nullable=True)
    estado = Column(String(50), nullable=True)
    extension_km = Column(String(50), nullable=True)
    comuna = Column(String(10), nullable=True)
    barrio = Column(String(100), nullable=True)
    ubicacion = Column(Text, nullable=True)
    geometry = Column(Text, nullable=True)

    # Metadatos de carga
    source_file = Column(String(255), nullable=True)
    row_number = Column(Integer, nullable=True)
    loaded_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<RawCiclovias(id={self.id}, nombre={self.nombre})>"


class StagingCiclovias(Base):
    """Tabla de staging con datos normalizados y validados."""

    __tablename__ = "stg_ciclovias"

    id = Column(Integer, primary_key=True, index=True)
    raw_id = Column(Integer, nullable=False, index=True)  # FK a raw_ciclovias.id
    run_id = Column(String(50), nullable=False, index=True)

    # Campos normalizados
    tipo_normalized = Column(String(100), nullable=True)
    nombre_normalized = Column(String(255), nullable=True)
    estado_normalized = Column(String(50), nullable=True)
    extension_km_numeric = Column(Float, nullable=True)  # coercionado a float
    comuna_code = Column(String(10), nullable=True)
    barrio_normalized = Column(String(100), nullable=True)
    ubicacion_normalized = Column(Text, nullable=True)
    geometry = Column(Text, nullable=True)

    # Flags de calidad y validación
    quality_flags = Column(JSON, nullable=True)  # dict de flags: altura_inconsistente, nulo_critico, etc.
    validation_warnings = Column(JSON, nullable=True)  # lista de advertencias de transformación
    is_valid = Column(Boolean, default=True)  # True si pasó todas las validaciones críticas

    # Metadatos de transformación
    transformed_at = Column(DateTime, nullable=False, server_default=func.now())
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<StagingCiclovias(id={self.id}, raw_id={self.raw_id}, is_valid={self.is_valid})>"