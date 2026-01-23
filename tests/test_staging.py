"""
Tests para validación y transformación de staging.
"""
import pytest
from sqlalchemy.orm import Session

from app.models.etl import CategoryCatalog, RawCiclovias, StagingCiclovias
from app.db.base import SessionLocal
from etl.transform_staging import StagingTransformer


@pytest.fixture
def db():
    """Crea una sesión de BD para tests."""
    db = SessionLocal()
    yield db
    db.close()


@pytest.fixture
def transformer(db: Session) -> StagingTransformer:
    """Crea una instancia de StagingTransformer."""
    return StagingTransformer(db)


class TestNormalization:
    """Tests para normalización de strings."""

    def test_normalize_string_trim_and_lower(self, transformer: StagingTransformer):
        """Normaliza strings: trim y lowercase."""
        assert transformer.normalize_string("  HELLO  ") == "hello"
        assert transformer.normalize_string("MiXeD CaSe") == "mixed case"

    def test_normalize_string_none(self, transformer: StagingTransformer):
        """Retorna None para valores nulos."""
        assert transformer.normalize_string(None) is None
        import pandas as pd
        assert transformer.normalize_string(pd.NA) is None

    def test_normalize_string_special_chars(self, transformer: StagingTransformer):
        """Maneja caracteres especiales."""
        assert transformer.normalize_string("café") == "café"
        assert transformer.normalize_string("  Sp@ce  ") == "sp@ce"


class TestCoercion:
    """Tests para coerción de tipos."""

    def test_coerce_to_float_valid(self, transformer: StagingTransformer):
        """Coerciona strings válidos a float."""
        assert transformer.coerce_to_float("10.5") == 10.5
        assert transformer.coerce_to_float("10,5") == 10.5  # formato europeo
        assert transformer.coerce_to_float("100") == 100.0

    def test_coerce_to_float_invalid(self, transformer: StagingTransformer):
        """Retorna None para conversiones inválidas."""
        assert transformer.coerce_to_float("abc") is None
        assert transformer.coerce_to_float("10.5.5") is None
        assert transformer.coerce_to_float(None) is None

    def test_coerce_to_float_negative(self, transformer: StagingTransformer):
        """Coerciona números negativos."""
        assert transformer.coerce_to_float("-10.5") == -10.5


class TestCategoryNormalization:
    """Tests para normalización de categorías."""

    def test_normalize_category_found(self, transformer: StagingTransformer, db: Session):
        """Encuentra categoría en catálogo."""
        # Asegurarse que existe en catálogo
        normalized, warning = transformer.normalize_category("operativa", "estado")
        assert normalized == "operativa"
        assert warning is None

    def test_normalize_category_not_found(self, transformer: StagingTransformer):
        """Retorna warning si no está en catálogo."""
        normalized, warning = transformer.normalize_category("unknownstate", "estado")
        assert normalized == "unknownstate"
        assert warning is not None
        assert "not found in catalog" in warning

    def test_normalize_category_case_insensitive(self, transformer: StagingTransformer):
        """Normalización es case-insensitive."""
        normalized, _ = transformer.normalize_category("OPERATIVA", "estado")
        assert normalized == "operativa"


class TestValidation:
    """Tests para validaciones de calidad."""

    def test_validate_extension_negative(self, transformer: StagingTransformer):
        """Detecta extensiones negativas."""
        flags = transformer.validate_extension(-5.0)
        assert flags is not None
        assert flags.get("negative_extension") is True

    def test_validate_extension_unrealistic(self, transformer: StagingTransformer):
        """Detecta extensiones poco realistas (>500km)."""
        flags = transformer.validate_extension(600.0)
        assert flags is not None
        assert flags.get("unrealistic_extension") is True

    def test_validate_extension_valid(self, transformer: StagingTransformer):
        """No genera flags para extensiones válidas."""
        flags = transformer.validate_extension(10.5)
        assert flags is None


class TestTransformRow:
    """Tests para transformación de filas."""

    def test_transform_row_complete_valid(
        self, transformer: StagingTransformer, db: Session
    ):
        """Transforma una fila completa y válida."""
        raw = RawCiclovias(
            nombre="Ciclovía 1",
            tipo="ciclopista",
            estado="operativa",
            extension_km="10.5",
            comuna="01",
            barrio="Centro",
            ubicacion="Av. Corrientes",
            geometry=None,
            run_id="test_run",
        )
        db.add(raw)
        db.commit()
        db.refresh(raw)

        staging = transformer.transform_row(raw, "test_run")

        assert staging.raw_id == raw.id
        assert staging.nombre_normalized == "ciclovía 1"
        assert staging.tipo_normalized == "ciclopista"
        assert staging.estado_normalized == "operativa"
        assert staging.extension_km_numeric == 10.5
        assert staging.is_valid is True
        assert staging.quality_flags is None or staging.quality_flags == {}

    def test_transform_row_missing_nombre(
        self, transformer: StagingTransformer, db: Session
    ):
        """Marca como inválido si falta nombre."""
        raw = RawCiclovias(
            nombre=None,  # Missing critical field
            tipo="ciclopista",
            estado="operativa",
            run_id="test_run",
        )
        db.add(raw)
        db.commit()
        db.refresh(raw)

        staging = transformer.transform_row(raw, "test_run")

        assert staging.is_valid is False
        assert staging.quality_flags is not None
        assert "missing_nombre" in staging.quality_flags

    def test_transform_row_invalid_extension(
        self, transformer: StagingTransformer, db: Session
    ):
        """Genera warning para extensión inválida."""
        raw = RawCiclovias(
            nombre="Ciclovía 1",
            tipo="ciclopista",
            estado="operativa",
            extension_km="invalid_number",
            run_id="test_run",
        )
        db.add(raw)
        db.commit()
        db.refresh(raw)

        staging = transformer.transform_row(raw, "test_run")

        assert staging.extension_km_numeric is None
        assert staging.validation_warnings is not None
        assert any("Could not coerce" in w for w in staging.validation_warnings)

    def test_transform_row_negative_extension(
        self, transformer: StagingTransformer, db: Session
    ):
        """Marca como inválido si extensión es negativa."""
        raw = RawCiclovias(
            nombre="Ciclovía 1",
            tipo="ciclopista",
            estado="operativa",
            extension_km="-10",
            run_id="test_run",
        )
        db.add(raw)
        db.commit()
        db.refresh(raw)

        staging = transformer.transform_row(raw, "test_run")

        assert staging.is_valid is False
        assert staging.quality_flags is not None
        assert "negative_extension" in staging.quality_flags


class TestTransformRun:
    """Tests para transformación de corrida completa."""

    def test_transform_run_success(self, transformer: StagingTransformer, db: Session):
        """Transforma correctamente una corrida."""
        run_id = "test_run_complete_unique_12345"

        # Limpiar cualquier dato anterior
        db.query(StagingCiclovias).filter(StagingCiclovias.run_id == run_id).delete()
        db.query(RawCiclovias).filter(RawCiclovias.run_id == run_id).delete()
        db.commit()

        # Crear algunos raw records
        for i in range(3):
            raw = RawCiclovias(
                nombre=f"Ciclovía {i}",
                tipo="ciclopista",
                estado="operativa",
                extension_km=f"{10 + i}",
                run_id=run_id,
            )
            db.add(raw)
        db.commit()

        result = transformer.transform_run(run_id)

        assert result["status"] == "success"
        assert result["rows_processed"] == 3
        assert result["rows_inserted"] == 3
        assert result["rows_failed"] == 0

        # Verificar que se crearon records en staging
        staging_count = db.query(StagingCiclovias).filter(
            StagingCiclovias.run_id == run_id
        ).count()
        assert staging_count == 3

    def test_transform_run_no_records(self, transformer: StagingTransformer, db: Session):
        """Maneja gracefully cuando no hay registros."""
        result = transformer.transform_run("nonexistent_run")

        assert result["status"] == "skipped"
        assert result["rows_processed"] == 0
        assert result["rows_inserted"] == 0
