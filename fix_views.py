from sqlalchemy import text
from app.db.base import SessionLocal
from etl.vistas_marts import VISTA_3_ESTADO_RED, VISTA_4_CONTINUIDAD_RED

db = SessionLocal()
for name, sql in [("vista_3_estado_red", VISTA_3_ESTADO_RED), ("vista_4_continuidad_red", VISTA_4_CONTINUIDAD_RED)]:
    try:
        print(f"Creating {name}...")
        db.execute(text(sql))
        db.commit()
        print(f"✓ {name} created")
    except Exception as e:
        print(f"✗ Error in {name}: {e}")
        db.rollback()
