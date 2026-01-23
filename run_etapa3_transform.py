"""
Script to execute ETAPA 3 transformation: staging → marts dimensions + facts
"""
from app.db.base import SessionLocal
from app.models.etl import ETLRun
from etl.transform_marts import MartsTransformer

db = SessionLocal()

# Get the most recent run
latest_run = db.query(ETLRun).order_by(ETLRun.id.desc()).first()

if not latest_run:
    print("❌ No ETL runs found")
else:
    print(f"Transforming run: {latest_run.run_id}")
    print(f"Status: {latest_run.status}")
    print(f"Rows processed: {latest_run.rows_processed}")
    print(f"Rows failed: {latest_run.rows_failed}")
    
    # Execute transformation
    transformer = MartsTransformer(db)
    result = transformer.transform_run(latest_run.run_id)
    
    print(f"\n{'='*60}")
    print("TRANSFORMATION RESULT")
    print(f"{'='*60}")
    print(f"Status: {result['status']}")
    print(f"Rows processed: {result['rows_processed']}")
    print(f"Rows loaded: {result['rows_loaded']}")
    
    if result.get('errors'):
        print(f"\nErrors encountered:")
        for err in result['errors'][:5]:  # Show first 5
            print(f"  - {err}")

db.close()
