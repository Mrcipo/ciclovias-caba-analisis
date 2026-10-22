"""
Run the full ETL for one CSV: raw -> staging -> marts -> analytical views.

Usage:
    python -m etl.run_pipeline data/ciclovias.csv [--dataset-version 2025-01-22]
"""
import argparse
import sys
from typing import Any, Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.base import SessionLocal
from etl.init_catalog import init_catalog
from etl.load_raw import CicloviasIngestion
from etl.transform_marts import MartsTransformer
from etl.transform_staging import StagingTransformer
from etl.vistas_marts import ALL_VIEWS


def create_views(db: Session) -> None:
    for _name, view_sql in ALL_VIEWS:
        db.execute(text(view_sql))
    db.commit()


def run_pipeline(
    db: Session, csv_path: str, dataset_version: Optional[str] = None
) -> dict[str, Any]:
    """Runs every ETL stage for ``csv_path`` and returns each stage's result."""
    init_catalog(db)

    raw = CicloviasIngestion(db).load_csv(csv_path, dataset_version)
    run_id = raw["run_id"]

    staging = StagingTransformer(db).transform_run(run_id)
    if staging["status"] != "success":
        raise RuntimeError(f"Staging transform failed: {staging}")

    marts = MartsTransformer(db).transform_run(run_id)
    if marts["status"] != "success":
        raise RuntimeError(f"Marts transform failed: {marts}")

    create_views(db)

    return {"run_id": run_id, "raw": raw, "staging": staging, "marts": marts}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("csv_path", help="Path to the ciclovias CSV")
    parser.add_argument("--dataset-version", default=None)
    args = parser.parse_args()

    db = SessionLocal()
    try:
        result = run_pipeline(db, args.csv_path, args.dataset_version)
    except Exception as exc:
        print(f"ETL failed: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()

    print(f"ETL run {result['run_id']} completed")
    for stage in ("raw", "staging", "marts"):
        stats = result[stage]
        print(f"  {stage:<8} processed={stats.get('rows_processed')} status={stats['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
