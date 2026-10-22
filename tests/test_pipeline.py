"""
End-to-end test for etl.run_pipeline: CSV -> raw -> staging -> marts -> views -> API.
"""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from app.models.etl import ETLRun, RawCiclovias, StagingCiclovias
from app.models.marts import DimBarrio, DimCalle, DimComuna, FactCicloviasSegments
from etl.run_pipeline import run_pipeline

SAMPLE_CSV = Path(__file__).parent / "data" / "ciclovias_sample.csv"


@pytest.fixture
def pipeline_result(db):
    result = run_pipeline(db, str(SAMPLE_CSV), dataset_version="test")
    yield result
    db.rollback()
    db.query(FactCicloviasSegments).delete()
    db.query(DimBarrio).delete()
    db.query(DimCalle).delete()
    db.query(DimComuna).delete()
    db.query(StagingCiclovias).delete()
    db.query(RawCiclovias).delete()
    db.query(ETLRun).delete()
    db.commit()


def test_pipeline_runs_every_stage(pipeline_result, db):
    assert pipeline_result["raw"]["rows_inserted"] == 5
    assert pipeline_result["staging"]["status"] == "success"
    assert pipeline_result["marts"]["status"] == "success"

    run_id = pipeline_result["run_id"]
    assert db.query(RawCiclovias).filter_by(run_id=run_id).count() == 5
    assert db.query(StagingCiclovias).filter_by(run_id=run_id).count() == 5
    # The row without a name is flagged invalid in staging.
    assert db.query(StagingCiclovias).filter_by(run_id=run_id, is_valid=False).count() == 1


def test_pipeline_feeds_the_analytical_views(pipeline_result, db):
    total = db.execute(text("SELECT total_segmentos FROM vista_resumen_general")).scalar()
    assert total == db.query(FactCicloviasSegments).count()
    assert total > 0


def test_api_serves_pipeline_output(pipeline_result):
    client = TestClient(app)

    response = client.get("/api/v1/analytics/preguntas/1/desigualdad-territorial")
    assert response.status_code == 200
