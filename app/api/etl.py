import tempfile
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.models.etl import ETLRun, StagingCiclovias
from app.schemas.etl import ETLRunResponse, IngestResponse, StagingCicloviaResponse
from etl.load_raw import CicloviasIngestion
from etl.transform_staging import StagingTransformer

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


@router.post("/staging/transform/{run_id}")
def transform_to_staging(run_id: str, db: Session = Depends(get_db)) -> dict:
    """
    Transforma datos raw a staging para una corrida específica.

    - Normaliza strings (trim, uppercase/lowercase)
    - Coerciona tipos (extensión a float)
    - Valida categorías contra catálogo
    - Genera flags de calidad
    - Registra warnings de validación
    """
    try:
        # Verificar que la corrida existe
        etl_run = db.query(ETLRun).filter(ETLRun.run_id == run_id).first()
        if not etl_run:
            raise HTTPException(status_code=404, detail=f"Corrida ETL '{run_id}' no encontrada")

        # Ejecutar transformación
        transformer = StagingTransformer(db)
        result = transformer.transform_run(run_id)

        return {
            "run_id": result["run_id"],
            "status": result["status"],
            "message": f"Transformación completada: {result['rows_inserted']} filas",
            "rows_processed": result["rows_processed"],
            "rows_inserted": result["rows_inserted"],
            "rows_failed": result.get("rows_failed", 0),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en transformación: {str(e)}")


@router.get("/staging", response_model=List[StagingCicloviaResponse])
def get_staging_data(
    skip: int = 0, limit: int = 100, only_valid: bool = False, db: Session = Depends(get_db)
) -> List[StagingCiclovias]:
    """
    Obtiene datos de staging.

    - `only_valid`: Si es True, solo retorna registros con is_valid=True
    """
    query = db.query(StagingCiclovias)
    if only_valid:
        query = query.filter(StagingCiclovias.is_valid)
    return query.order_by(StagingCiclovias.transformed_at.desc()).offset(skip).limit(limit).all()


@router.get("/staging/quality-report/{run_id}")
def get_quality_report(run_id: str, db: Session = Depends(get_db)) -> dict:
    """
    Genera reporte de calidad de datos para una corrida de staging.

    - Total de registros procesados
    - Registros válidos vs inválidos
    - Top 10 flags de calidad más frecuentes
    - Top 10 warnings más frecuentes
    """
    try:
        staging_records = (
            db.query(StagingCiclovias)
            .filter(StagingCiclovias.run_id == run_id)
            .all()
        )

        if not staging_records:
            raise HTTPException(
                status_code=404, detail=f"No hay datos de staging para la corrida '{run_id}'"
            )

        total = len(staging_records)
        valid = sum(1 for r in staging_records if r.is_valid)
        invalid = total - valid

        # Contar flags
        flag_counts = {}
        for record in staging_records:
            if record.quality_flags:
                for flag_name in record.quality_flags.keys():
                    flag_counts[flag_name] = flag_counts.get(flag_name, 0) + 1

        # Contar warnings
        warning_counts = {}
        for record in staging_records:
            if record.validation_warnings:
                for warning in record.validation_warnings:
                    warning_counts[warning] = warning_counts.get(warning, 0) + 1

        return {
            "run_id": run_id,
            "total_records": total,
            "valid_records": valid,
            "invalid_records": invalid,
            "validity_rate": round(valid / total * 100, 2) if total > 0 else 0,
            "top_quality_flags": sorted(
                flag_counts.items(), key=lambda x: x[1], reverse=True
            )[:10],
            "top_warnings": sorted(
                warning_counts.items(), key=lambda x: x[1], reverse=True
            )[:10],
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en reporte: {str(e)}")