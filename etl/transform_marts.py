"""
Transformador de staging → dimensiones + hechos para ETAPA 3.
"""
import re
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.etl import StagingCiclovias
from app.models.marts import (
    DimBarrio,
    DimBicisendaType,
    DimCalle,
    DimCicloObservacion,
    DimComuna,
    FactCicloviasSegments,
)


class MartsTransformer:
    """Transforma staging → dimensiones + tabla de hechos."""

    # Mapeos estáticos de bicisenda types
    BICISENDA_TYPES = [
        {"code": "ciclovía", "name": "Ciclovía", "is_operational": True},
        {"code": "ciclocarril", "name": "Ciclocarril", "is_operational": True},
        {"code": "senda", "name": "Senda", "is_operational": True},
        {"code": "en_obra", "name": "En Construcción", "is_operational": False},
        {"code": "proyectada", "name": "Proyectada", "is_operational": False},
        {"code": "interrumpida", "name": "Interrumpida por Obras", "is_operational": False},
    ]

    def __init__(self, db: Session):
        self.db = db
        self._init_dimensions()

    def _init_dimensions(self) -> None:
        """Inicializa dimensiones estáticas."""
        # Inicializar bicisenda types si no existen
        for btype in self.BICISENDA_TYPES:
            existing = self.db.query(DimBicisendaType).filter(
                DimBicisendaType.type_code == btype["code"]
            ).first()
            if not existing:
                dim = DimBicisendaType(
                    type_code=btype["code"],
                    type_name=btype["name"],
                    is_operational=btype["is_operational"],
                )
                self.db.add(dim)
        self.db.commit()

    def _get_or_create_comuna(self, comuna_code: Optional[str]) -> Optional[int]:
        """Get or create comuna dimension."""
        if not comuna_code:
            return None
        
        existing = self.db.query(DimComuna).filter(
            DimComuna.comuna_code == comuna_code
        ).first()
        
        if existing:
            return existing.id
        
        # Create new
        dim = DimComuna(
            comuna_code=comuna_code,
            comuna_name=f"Comuna {comuna_code}",  # Can be improved with mapping
        )
        self.db.add(dim)
        self.db.flush()
        return dim.id

    def _get_or_create_barrio(self, barrio_name: Optional[str], comuna_code: Optional[str]) -> Optional[int]:
        """Get or create barrio dimension."""
        if not barrio_name:
            return None
        
        existing = self.db.query(DimBarrio).filter(
            DimBarrio.barrio_name == barrio_name
        ).first()
        
        if existing:
            return existing.id
        
        dim = DimBarrio(
            barrio_name=barrio_name,
            comuna_code=comuna_code,
        )
        self.db.add(dim)
        self.db.flush()
        return dim.id

    def _get_or_create_calle(
        self,
        calle_nombre: Optional[str],
        tipo_calle: Optional[str] = None,
        sentido: Optional[str] = None,
        cod_sentido: Optional[str] = None,
        lado_ciclo: Optional[str] = None,
        red_tp: bool = False,
    ) -> Optional[int]:
        """Get or create calle dimension."""
        if not calle_nombre:
            return None
        
        existing = self.db.query(DimCalle).filter(
            DimCalle.calle_nombre == calle_nombre
        ).first()
        
        if existing:
            return existing.id
        
        dim = DimCalle(
            calle_nombre=calle_nombre,
            tipo_calle=tipo_calle,
            sentido=sentido,
            cod_sentido=cod_sentido,
            lado_ciclo=lado_ciclo,
            red_transporte_pesado=red_tp,
        )
        self.db.add(dim)
        self.db.flush()
        return dim.id

    def _get_bicisenda_type_id(self, bicisenda_normalized: Optional[str]) -> Optional[int]:
        """Get bicisenda type ID."""
        if not bicisenda_normalized:
            return None
        
        dim = self.db.query(DimBicisendaType).filter(
            DimBicisendaType.type_code == bicisenda_normalized
        ).first()
        
        return dim.id if dim else None

    def _get_or_create_observacion(self, obs_text: Optional[str]) -> Optional[int]:
        """Get or create ciclo observación dimension."""
        if not obs_text:
            return None
        
        existing = self.db.query(DimCicloObservacion).filter(
            DimCicloObservacion.observation_text == obs_text
        ).first()
        
        if existing:
            return existing.id
        
        dim = DimCicloObservacion(
            observation_text=obs_text,
            observation_category="general",
        )
        self.db.add(dim)
        self.db.flush()
        return dim.id

    def _extract_length(self, row: StagingCiclovias) -> Optional[float]:
        """Extract numeric length from staging."""
        return row.extension_km_numeric

    def _determine_is_operational(self, tipo: Optional[str], warnings: Optional[list]) -> bool:
        """Determine if segment is operational."""
        if not tipo:
            return False
        
        tipo_lower = str(tipo).lower()
        
        # Operational if it's ciclopista, ciclocarril or senda (not en obra, etc)
        if any(x in tipo_lower for x in ["ciclopista", "ciclocarril", "senda"]):
            return True
        
        return False

    def transform_run(self, run_id: str) -> Dict[str, Any]:
        """Transform all staging records for a run into marts."""
        
        # Get all staging records for this run
        staging_records = self.db.query(StagingCiclovias).filter(
            StagingCiclovias.run_id == run_id,
            StagingCiclovias.is_valid == True,  # Only valid records
        ).all()
        
        if not staging_records:
            return {
                "run_id": run_id,
                "status": "skipped",
                "message": "No valid staging records found",
                "rows_processed": 0,
                "rows_loaded": 0,
            }
        
        rows_processed = 0
        rows_loaded = 0
        errors = []
        
        try:
            for staging in staging_records:
                rows_processed += 1
                
                try:
                    # Create dimension records
                    dim_comuna_id = self._get_or_create_comuna(staging.comuna_code)
                    dim_barrio_id = self._get_or_create_barrio(
                        staging.barrio_normalized,
                        staging.comuna_code,
                    )
                    dim_calle_id = self._get_or_create_calle(
                        staging.nombre_normalized,
                    )
                    dim_bicisenda_id = self._get_bicisenda_type_id(staging.tipo_normalized)
                    dim_observacion_id = None
                    if staging.validation_warnings:
                        dim_observacion_id = self._get_or_create_observacion(
                            staging.validation_warnings[0] if staging.validation_warnings else None
                        )
                    
                    # Create fact record
                    fact = FactCicloviasSegments(
                        dim_calle_id=dim_calle_id,
                        dim_comuna_id=dim_comuna_id,
                        dim_barrio_id=dim_barrio_id,
                        dim_bicisenda_type_id=dim_bicisenda_id,
                        dim_ciclo_observacion_id=dim_observacion_id,
                        staging_id=staging.id,
                        run_id=run_id,
                        length_km=self._extract_length(staging),
                        observation_notes=staging.validation_warnings[0] if staging.validation_warnings else None,
                        is_operational=self._determine_is_operational(
                            staging.tipo_normalized,
                            staging.validation_warnings,
                        ),
                    )
                    
                    self.db.add(fact)
                    rows_loaded += 1
                    
                    # Commit every 100 rows
                    if rows_processed % 100 == 0:
                        self.db.commit()
                
                except Exception as e:
                    errors.append(f"Row {rows_processed}: {str(e)}")
                    continue
            
            # Final commit
            self.db.commit()
            
            return {
                "run_id": run_id,
                "status": "success",
                "rows_processed": rows_processed,
                "rows_loaded": rows_loaded,
                "errors": errors if errors else None,
            }
        
        except Exception as e:
            return {
                "run_id": run_id,
                "status": "failed",
                "error": str(e),
                "rows_processed": rows_processed,
                "rows_loaded": rows_loaded,
            }
