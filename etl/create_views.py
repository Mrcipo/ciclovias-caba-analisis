"""
Script para crear vistas materializadas de análisis en PostgreSQL.
"""
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.base import SessionLocal
from etl.vistas_marts import ALL_VIEWS


def create_analytical_views(db: Session = None) -> None:
    """Crea todas las vistas analíticas en la BD."""
    if db is None:
        db = SessionLocal()

    print("Creando vistas analíticas para ETAPA 3...")
    
    for view_name, view_sql in ALL_VIEWS:
        try:
            print(f"  ✓ Creando {view_name}...")
            db.execute(text(view_sql))
            db.commit()
        except Exception as e:
            print(f"  ✗ Error en {view_name}: {e}")
            db.rollback()
    
    print("\n✓ Vistas analíticas creadas exitosamente")


if __name__ == "__main__":
    create_analytical_views()
