"""
Transformación de raw → staging con normalización y validación.
"""
import re
from typing import Any, Optional

import pandas as pd
from sqlalchemy.orm import Session

from app.models.etl import CategoryCatalog, RawCiclovias, StagingCiclovias


class StagingTransformer:
    """Transforma datos de raw a staging con normalización y flags de calidad."""

    # Mapeos de categorías conocidas (se pueden cargar desde DB)
    ESTADO_MAP = {
        "operativa": "operativa",
        "operativo": "operativa",
        "en_construccion": "en_construccion",
        "en construcción": "en_construccion",
        "planificada": "planificada",
        "proyectada": "proyectada",
    }

    TIPO_MAP = {
        "ciclocarril": "ciclocarril",
        "ciclopista": "ciclopista",
        "senda": "senda",
        "ciclovía": "ciclopista",
        "ciclovias": "ciclopista",
    }

    def __init__(self, db: Session):
        self.db = db
        self._load_catalog()

    def _load_catalog(self) -> None:
        """Carga el catálogo de categorías desde la BD."""
        self.catalog = {}
        categories = self.db.query(CategoryCatalog).filter(CategoryCatalog.is_active).all()
        for cat in categories:
            key = (cat.category_type, cat.category_value.lower())
            self.catalog[key] = cat.normalized_value

    def normalize_string(self, value: Optional[str]) -> Optional[str]:
        """Normaliza strings: trim, lower, whitespace."""
        if value is None or pd.isna(value):
            return None
        return str(value).strip().lower()

    def coerce_to_float(self, value: Optional[str]) -> Optional[float]:
        """Coerciona string a float, maneja errores gracefully."""
        if value is None or pd.isna(value):
            return None
        try:
            # Intenta conversión directa
            return float(str(value).replace(",", "."))
        except (ValueError, TypeError):
            return None

    def normalize_category(
        self, value: Optional[str], category_type: str
    ) -> tuple[Optional[str], Optional[str]]:
        """
        Normaliza categoría usando catálogo.
        Retorna (normalized_value, warning_if_any).
        """
        if value is None or pd.isna(value):
            return None, None

        normalized = self.normalize_string(value)
        key = (category_type, normalized)

        if key in self.catalog:
            return self.catalog[key], None
        else:
            # No encontrada en catálogo, usa la normalizada como fallback
            return normalized, f"Category '{value}' not found in catalog for type '{category_type}'"

    def validate_extension(self, ext_numeric: Optional[float]) -> Optional[dict[str, Any]]:
        """Valida extensión (ej: inconsistencias de altura)."""
        flags = {}
        if ext_numeric is not None:
            if ext_numeric < 0:
                flags["negative_extension"] = True
            if ext_numeric > 500:  # >500km es probablemente un error
                flags["unrealistic_extension"] = True
        return flags if flags else None

    def parse_temporal_metadata(self, row: dict[str, Any]) -> Optional[dict[str, Any]]:
        """Parser temporal desde CICLO_OBSE si aplica (placeholder para etapa futura)."""
        # TODO: Implementar parsing de CICLO_OBSE
        return None

    def transform_row(self, raw_record: RawCiclovias, run_id: str) -> StagingCiclovias:
        """Transforma una fila de raw a staging."""
        warnings = []
        quality_flags = {}

        # Normalización de strings
        nombre_normalized = self.normalize_string(raw_record.nombre)
        barrio_normalized = self.normalize_string(raw_record.barrio)
        ubicacion_normalized = self.normalize_string(raw_record.ubicacion)

        # Coerción de tipos
        extension_km_numeric = self.coerce_to_float(raw_record.extension_km)
        if raw_record.extension_km is not None and extension_km_numeric is None:
            warnings.append(f"Could not coerce extension_km: '{raw_record.extension_km}' to float")

        # Normalización de categorías
        estado_normalized, estado_warning = self.normalize_category(raw_record.estado, "estado")
        if estado_warning:
            warnings.append(estado_warning)

        tipo_normalized, tipo_warning = self.normalize_category(raw_record.tipo, "tipo")
        if tipo_warning:
            warnings.append(tipo_warning)

        # Validaciones de calidad
        ext_flags = self.validate_extension(extension_km_numeric)
        if ext_flags:
            quality_flags.update(ext_flags)

        # Nulos críticos
        if nombre_normalized is None:
            quality_flags["missing_nombre"] = True
            warnings.append("Missing critical field: nombre")

        # Determine is_valid
        is_valid = not any(
            key in quality_flags for key in ["missing_nombre", "negative_extension"]
        )

        # Crear record de staging
        staging = StagingCiclovias(
            raw_id=raw_record.id,
            run_id=run_id,
            tipo_normalized=tipo_normalized,
            nombre_normalized=nombre_normalized,
            estado_normalized=estado_normalized,
            extension_km_numeric=extension_km_numeric,
            comuna_code=self.normalize_string(raw_record.comuna),
            barrio_normalized=barrio_normalized,
            ubicacion_normalized=ubicacion_normalized,
            geometry=raw_record.geometry,
            quality_flags=quality_flags if quality_flags else None,
            validation_warnings=warnings if warnings else None,
            is_valid=is_valid,
        )

        return staging

    def transform_run(self, run_id: str) -> dict[str, Any]:
        """Transforma todos los raw records de una corrida a staging."""
        # Obtener todos los raw records de esta corrida
        raw_records = self.db.query(RawCiclovias).filter(RawCiclovias.run_id == run_id).all()

        if not raw_records:
            return {
                "run_id": run_id,
                "status": "skipped",
                "message": "No raw records found for this run",
                "rows_processed": 0,
                "rows_inserted": 0,
            }

        rows_processed = 0
        rows_inserted = 0
        rows_failed = 0

        try:
            for raw_record in raw_records:
                rows_processed += 1
                try:
                    staging = self.transform_row(raw_record, run_id)
                    self.db.add(staging)
                    rows_inserted += 1

                    # Commit cada 100 filas
                    if rows_processed % 100 == 0:
                        self.db.commit()
                except Exception as e:
                    rows_failed += 1
                    print(f"Error transforming raw_id={raw_record.id}: {e}")
                    continue

            # Commit final
            self.db.commit()

            return {
                "run_id": run_id,
                "status": "success",
                "rows_processed": rows_processed,
                "rows_inserted": rows_inserted,
                "rows_failed": rows_failed,
            }

        except Exception as e:
            print(f"Error during staging transformation: {e}")
            return {
                "run_id": run_id,
                "status": "failed",
                "error": str(e),
                "rows_processed": rows_processed,
                "rows_inserted": rows_inserted,
                "rows_failed": rows_failed,
            }
