import tempfile
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.models.etl import ETLRun
from app.schemas.etl import ETLRunResponse, IngestResponse
from etl.load_raw import CicloviasIngestion

router = APIRouter(prefix="/etl", tags=["ETL"])


@router.post("/ingest/ciclovias", response_model=IngestResponse)
async def ingest_ciclovias_csv(
    file: UploadFile = File(...),
    dataset_version: str = None,
    db: Session = Depends(get_db),
) -> IngestResponse:
    """
    Ingesta archivo CSV de ciclovías a tabla raw.

    - Valida el schema del CSV
    - Normaliza nombres de columnas
    - Registra errores de validación
    - Crea log de auditoría
    """
    # Validar que sea CSV
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Solo se aceptan archivos CSV")

    try:
        # Guardar archivo temporalmente
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name

        # Ejecutar ingesta
        ingestion = CicloviasIngestion(db)
        result = ingestion.load_csv(tmp_file_path, dataset_version)

        # Limpiar archivo temporal
        Path(tmp_file_path).unlink()

        return IngestResponse(
            run_id=result["run_id"],
            status=result["status"],
            message=f"Ingesta completada: {result['rows_inserted']} filas insertadas, {result['rows_failed']} fallidas",
            rows_processed=result["rows_processed"],
            rows_inserted=result["rows_inserted"],
            rows_failed=result["rows_failed"],
            errors=result.get("validation_errors"),
            started_at=ingestion.etl_run.started_at,
            finished_at=ingestion.etl_run.finished_at,
        )

    except Exception as e:
        # Limpiar archivo temporal si existe
        if "tmp_file_path" in locals():
            Path(tmp_file_path).unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Error en ingesta: {str(e)}")


@router.get("/runs", response_model=List[ETLRunResponse])
def get_etl_runs(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
) -> List[ETLRun]:
    """Obtiene historial de corridas ETL."""
    runs = db.query(ETLRun).order_by(ETLRun.started_at.desc()).offset(skip).limit(limit).all()
    return runs


@router.get("/runs/{run_id}", response_model=ETLRunResponse)
def get_etl_run(run_id: str, db: Session = Depends(get_db)) -> ETLRun:
    """Obtiene detalle de una corrida ETL específica."""
    run = db.query(ETLRun).filter(ETLRun.run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Corrida ETL no encontrada")
    return run