"""
Script para inicializar catálogo de categorías.
Ejecutar: python -c "from etl.init_catalog import init_catalog; init_catalog()"
"""
from sqlalchemy.orm import Session

from app.db.base import SessionLocal
from app.models.etl import CategoryCatalog

# Definir valores por defecto del catálogo
DEFAULT_CATEGORIES = [
    # Estado de ciclovías
    ("estado", "operativa", "operativa", "Estado operativo"),
    ("estado", "operativo", "operativa", "Alias de operativa"),
    ("estado", "en construcción", "en_construccion", "En fase de construcción"),
    ("estado", "en_construccion", "en_construccion", "En fase de construcción (normalizado)"),
    ("estado", "planificada", "planificada", "Fase de planificación"),
    ("estado", "proyectada", "proyectada", "Proyectada pero no iniciada"),
    # Tipo de ciclovía
    ("tipo", "ciclocarril", "ciclocarril", "Ciclocarril separado del tránsito vehicular"),
    ("tipo", "ciclopista", "ciclopista", "Ciclopista aislada o integrada"),
    ("tipo", "ciclovía", "ciclopista", "Ciclovía (alias de ciclopista)"),
    ("tipo", "ciclovias", "ciclopista", "Ciclovías (plural, normalizado)"),
    ("tipo", "senda", "senda", "Senda para circulación de ciclos"),
]


def init_catalog(db: Session = None) -> None:
    """Inicializa el catálogo de categorías en la BD."""
    if db is None:
        db = SessionLocal()

    # Verificar si ya existen registros
    count = db.query(CategoryCatalog).count()
    if count > 0:
        print(f"Catálogo ya contiene {count} registros. Saltando inicialización.")
        return

    print("Inicializando catálogo de categorías...")
    for category_type, category_value, normalized_value, notes in DEFAULT_CATEGORIES:
        cat = CategoryCatalog(
            category_type=category_type,
            category_value=category_value,
            normalized_value=normalized_value,
            version=1,
            is_active=True,
            notes=notes,
        )
        db.add(cat)

    db.commit()
    print(f"✓ Catálogo inicializado con {len(DEFAULT_CATEGORIES)} categorías")


if __name__ == "__main__":
    init_catalog()
