import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import pandas as pd
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.db.base import SessionLocal
from app.models.etl import ETLRun, RawCiclovias
from app.schemas.etl import RawCicloviaSchema


class CicloviasIngestion:
    """Clase para manejar la ingesta de datos de ciclovías."""

    def __init__(self, db: Session):
        self.db = db
        self.run_id = f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        self.etl_run: Optional[ETLRun] = None

    def normalize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normaliza nombres de columnas."""
        # Convertir a minúsculas y reemplazar espacios/caracteres especiales
        df.columns = (
            df.columns.str.lower()
            .str.strip()
            .str.replace(" ", "_")
            .str.replace(".", "_")
            .str.replace("-", "_")
            .str.replace("(", "")
            .str.replace(")", "")
            .str.normalize("NFKD")
            .str.encode("ascii", errors="ignore")
            .str.decode("utf-8")
        )
        return df

    def validate_row(self, row: dict[str, Any], row_num: int) -> tuple[bool, Optional[dict]]:
        """Valida una fila usando Pydantic."""
        try:
            RawCicloviaSchema(**row)
            return True, None
        except ValidationError as e:
            return False, {"row": row_num, "errors": e.errors()}

    def create_etl_run(self, dataset_name: str, dataset_version: Optional[str] = None) -> ETLRun:
        """Crea registro de corrida ETL."""
        etl_run = ETLRun(
            run_id=self.run_id,
            dataset_name=dataset_name,
            dataset_version=dataset_version,
            status="running",
            started_at=datetime.now(),
        )
        self.db.add(etl_run)
        self.db.commit()
        self.db.refresh(etl_run)
        self.etl_run = etl_run
        return etl_run

    def update_etl_run(
        self,
        status: str,
        rows_processed: int = 0,
        rows_inserted: int = 0,
        rows_failed: int = 0,
        errors: Optional[list] = None,
    ) -> None:
        """Actualiza registro de corrida ETL."""
        if self.etl_run:
            self.etl_run.status = status
            self.etl_run.rows_processed = rows_processed
            self.etl_run.rows_inserted = rows_inserted
            self.etl_run.rows_failed = rows_failed
            self.etl_run.finished_at = datetime.now()
            if errors:
                self.etl_run.errors = {"validation_errors": errors}
            self.db.commit()

    def load_csv(
        self, file_path: str, dataset_version: Optional[str] = None
    ) -> dict[str, Any]:
        """Carga CSV a tabla raw con validación."""
        try:
            # Crear registro ETL
            file_name = Path(file_path).name
            self.create_etl_run(dataset_name="ciclovias", dataset_version=dataset_version)

            # Leer CSV
            df = pd.read_csv(file_path, encoding="utf-8")
            df = self.normalize_column_names(df)

            rows_processed = 0
            rows_inserted = 0
            rows_failed = 0
            validation_errors = []

            # Procesar cada fila
            for idx, row in df.iterrows():
                rows_processed += 1
                row_data = row.to_dict()

                # Validar fila
                is_valid, error = self.validate_row(row_data, idx + 1)

                # Crear registro raw
                raw_record = RawCiclovias(
                    run_id=self.run_id,
                    tipo=row_data.get("tipo"),
                    nombre=row_data.get("nombre"),
                    estado=row_data.get("estado"),
                    extension_km=str(row_data.get("extension_km")) if row_data.get("extension_km") else None,
                    comuna=row_data.get("comuna"),
                    barrio=row_data.get("barrio"),
                    ubicacion=row_data.get("ubicacion"),
                    geometry=row_data.get("geometry"),
                    source_file=file_name,
                    row_number=idx + 1,
                    is_valid=is_valid,
                    load_metadata=error if not is_valid else None,
                )

                self.db.add(raw_record)

                if is_valid:
                    rows_inserted += 1
                else:
                    rows_failed += 1
                    validation_errors.append(error)

                # Commit cada 100 filas
                if rows_processed % 100 == 0:
                    self.db.commit()

            # Commit final
            self.db.commit()

            # Actualizar ETL run
            self.update_etl_run(
                status="success",
                rows_processed=rows_processed,
                rows_inserted=rows_inserted,
                rows_failed=rows_failed,
                errors=validation_errors if validation_errors else None,
            )

            return {
                "run_id": self.run_id,
                "status": "success",
                "rows_processed": rows_processed,
                "rows_inserted": rows_inserted,
                "rows_failed": rows_failed,
                "validation_errors": validation_errors,
            }

        except Exception as e:
            # Actualizar ETL run con error
            if self.etl_run:
                self.update_etl_run(
                    status="failed",
                    errors=[{"error": str(e), "type": type(e).__name__}],
                )
            self.db.rollback()
            raise e


def ingest_csv(file_path: str, dataset_version: Optional[str] = None) -> dict[str, Any]:
    """Función principal de ingesta."""
    db = SessionLocal()
    try:
        ingestion = CicloviasIngestion(db)
        result = ingestion.load_csv(file_path, dataset_version)
        return result
    finally:
        db.close()


if __name__ == "__main__":
    # Ejemplo de uso
    import sys

    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        result = ingest_csv(file_path)
        print(f"Ingesta completada: {result}")
    else:
        print("Uso: python -m etl.load_raw <ruta_al_csv>")