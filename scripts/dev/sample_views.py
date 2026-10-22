from app.db.base import SessionLocal
from sqlalchemy import text

db = SessionLocal()

views = [
    "vista_1_desigualdad_territorial",
    "vista_2_barrios_peor_acceso", 
    "vista_resumen_general",
]

for view in views:
    print(f"\n{'='*60}")
    print(f"VIEW: {view}")
    print('='*60)
    query = f"SELECT * FROM {view} LIMIT 5"
    result = db.execute(text(query))
    
    # Get column names
    cols = result.keys()
    print(" | ".join([str(c)[:20] for c in cols]))
    print("-" * 120)
    
    for row in result:
        print(" | ".join([str(v)[:20] if v is not None else "NULL" for v in row]))

db.close()
