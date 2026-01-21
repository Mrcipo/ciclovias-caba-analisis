from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.sql import func

from app.db.base import Base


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
    etl_metadata = Column(JSON, nullable=True)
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
    is_valid = Column(Boolean, default=True)
    load_metadata = Column(JSON, nullable=True)
    loaded_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<RawCiclovias(id={self.id}, nombre={self.nombre})>"