"""
Modelo dimensional para ETAPA 3 — Marts analíticos.
Contiene dimensiones y tabla de hechos.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.sql import func

from app.db.base import Base


class DimComuna(Base):
    """Dimensión de comunas de CABA."""

    __tablename__ = "dim_comuna"

    id = Column(Integer, primary_key=True, index=True)
    comuna_code = Column(String(10), unique=True, nullable=False, index=True)
    comuna_name = Column(String(100), nullable=False)
    is_valid = Column(Boolean, default=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<DimComuna(code={self.comuna_code}, name={self.comuna_name})>"


class DimBarrio(Base):
    """Dimensión de barrios de CABA."""

    __tablename__ = "dim_barrio"

    id = Column(Integer, primary_key=True, index=True)
    barrio_name = Column(String(100), nullable=False, unique=True, index=True)
    comuna_code = Column(String(10), ForeignKey("dim_comuna.comuna_code"), nullable=True)
    is_valid = Column(Boolean, default=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<DimBarrio(name={self.barrio_name}, comuna={self.comuna_code})>"


class DimCalle(Base):
    """Dimensión de calles de CABA."""

    __tablename__ = "dim_calle"

    id = Column(Integer, primary_key=True, index=True)
    calle_nombre = Column(String(255), nullable=False, unique=True, index=True)
    tipo_calle = Column(String(50), nullable=True)  # calle, avenida, pasaje, etc.
    sentido = Column(String(50), nullable=True)  # doble mano, sentido único, etc.
    cod_sentido = Column(String(10), nullable=True)
    lado_ciclo = Column(String(10), nullable=True)  # izquierda, derecha
    red_transporte_pesado = Column(Boolean, default=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<DimCalle(nombre={self.calle_nombre}, tipo={self.tipo_calle})>"


class DimBicisendaType(Base):
    """Dimensión de tipos de infraestructura ciclista."""

    __tablename__ = "dim_bicisenda_type"

    id = Column(Integer, primary_key=True, index=True)
    type_name = Column(String(100), nullable=False, unique=True)
    type_code = Column(String(50), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    is_operational = Column(Boolean, default=False)  # ¿Está lista para usar?
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<DimBicisendaType(name={self.type_name})>"


class DimCicloObservacion(Base):
    """Dimensión de observaciones/estados de ciclovías."""

    __tablename__ = "dim_ciclo_observacion"

    id = Column(Integer, primary_key=True, index=True)
    observation_text = Column(String(500), nullable=False, unique=True)
    observation_category = Column(String(100), nullable=True)  # construcción, interrupción, etc.
    severity = Column(String(20), nullable=True)  # crítico, moderado, leve
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<DimCicloObservacion(cat={self.observation_category})>"


class FactCicloviasSegments(Base):
    """Tabla de hechos: cada fila es un segmento de ciclovía."""

    __tablename__ = "fact_ciclovias_segments"

    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys a dimensiones
    dim_calle_id = Column(Integer, ForeignKey("dim_calle.id"), nullable=False, index=True)
    dim_comuna_id = Column(Integer, ForeignKey("dim_comuna.id"), nullable=True, index=True)
    dim_barrio_id = Column(Integer, ForeignKey("dim_barrio.id"), nullable=True, index=True)
    dim_bicisenda_type_id = Column(Integer, ForeignKey("dim_bicisenda_type.id"), nullable=True, index=True)
    dim_ciclo_observacion_id = Column(Integer, ForeignKey("dim_ciclo_observacion.id"), nullable=True, index=True)
    
    # Referencia a datos staging
    staging_id = Column(Integer, nullable=False, index=True)  # reference a stg_ciclovias.id
    run_id = Column(String(50), nullable=False, index=True)
    
    # Medidas
    length_km = Column(Float, nullable=True)  # Longitud en km
    
    # Atributos descriptivos
    observation_notes = Column(Text, nullable=True)
    is_operational = Column(Boolean, default=False)
    
    # Fechas (extraídas de CICLO_OBSE si aplica)
    construction_date = Column(DateTime, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
    
    def __repr__(self) -> str:
        return f"<FactCicloviasSegments(id={self.id}, calle_id={self.dim_calle_id}, length={self.length_km})>"
