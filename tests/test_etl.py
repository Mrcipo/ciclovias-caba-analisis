"""
Tests para módulo ETL: carga raw y transformación a marts.
"""
import pytest
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.etl import ETLRun, RawCiclovias, StagingCiclovias
from app.models.marts import (
    DimBarrio, DimCalle, DimComuna, FactCicloviasSegments
)
from etl.load_raw import CicloviasIngestion
from etl.transform_marts import MartsTransformer


@pytest.fixture
def db_session(db: Session):
    """Proporciona sesión de DB limpia para tests."""
    yield db
    # Cleanup después de cada test
    db.query(FactCicloviasSegments).delete()
    db.query(DimBarrio).delete()
    db.query(DimCalle).delete()
    db.query(DimComuna).delete()
    db.query(StagingCiclovias).delete()
    db.query(RawCiclovias).delete()
    db.query(ETLRun).delete()
    db.commit()


class TestCicloviasIngestion:
    """Tests para carga de datos raw."""
    
    def test_normalize_column_names(self, db_session):
        """Debe normalizar nombres de columnas."""
        ingestion = CicloviasIngestion(db_session)
        
        # Crear DF con nombres variados
        import pandas as pd
        df = pd.DataFrame({
            "Nombre Calle": ["Avenida 9 de Julio"],
            "Comuna (code)": [1],
            "EXTENSIÓN-KM": [1.5],
        })
        
        normalized = ingestion.normalize_column_names(df)
        
        # Debe convertir a minúsculas y reemplazar caracteres
        assert "nombre_calle" in normalized.columns
        assert "comuna_code" in normalized.columns
        assert "extension_km" in normalized.columns
    
    def test_create_etl_run(self, db_session):
        """Debe crear registro de corrida ETL."""
        ingestion = CicloviasIngestion(db_session)
        
        etl_run = ingestion.create_etl_run(
            dataset_name="ciclovias",
            dataset_version="2025-01-22"
        )
        
        assert etl_run is not None
        assert etl_run.dataset_name == "ciclovias"
        assert etl_run.dataset_version == "2025-01-22"
        assert etl_run.status == "running"
        assert etl_run.started_at is not None
        
        # Debe estar en BD
        fetched = db_session.query(ETLRun).filter(
            ETLRun.run_id == etl_run.run_id
        ).first()
        assert fetched is not None
    
    def test_update_etl_run(self, db_session):
        """Debe actualizar registro de corrida."""
        ingestion = CicloviasIngestion(db_session)
        
        etl_run = ingestion.create_etl_run("ciclovias")
        ingestion.update_etl_run(
            status="success",
            rows_processed=100,
            rows_inserted=95,
            rows_failed=5,
        )
        
        # Refetch
        updated = db_session.query(ETLRun).filter(
            ETLRun.run_id == etl_run.run_id
        ).first()
        
        assert updated.status == "success"
        assert updated.rows_processed == 100
        assert updated.rows_inserted == 95
        assert updated.rows_failed == 5
        assert updated.finished_at is not None


class TestMartsTransformer:
    """Tests para transformación staging → marts."""
    
    def test_init_dimensions(self, db_session):
        """Debe inicializar dimensiones estáticas."""
        transformer = MartsTransformer(db_session)
        
        # Debe haber creado tipos de bicisenda
        from app.models.marts import DimBicisendaType
        types_count = db_session.query(DimBicisendaType).count()
        
        assert types_count == 6  # Esperados 6 tipos
    
    def test_get_or_create_comuna(self, db_session):
        """Debe obtener o crear comuna."""
        transformer = MartsTransformer(db_session)
        
        # Crear primera vez
        id1 = transformer._get_or_create_comuna("01")
        assert id1 is not None
        
        # Get segunda vez (debe ser mismo ID)
        id2 = transformer._get_or_create_comuna("01")
        assert id1 == id2
        
        # Crear diferente
        id3 = transformer._get_or_create_comuna("02")
        assert id3 != id1
    
    def test_get_or_create_calle(self, db_session):
        """Debe obtener o crear calle."""
        transformer = MartsTransformer(db_session)
        
        # Crear
        id1 = transformer._get_or_create_calle(
            "Av. 9 de Julio",
            tipo_calle="avenida"
        )
        assert id1 is not None
        
        # Get (mismo ID)
        id2 = transformer._get_or_create_calle(
            "Av. 9 de Julio",
            tipo_calle="avenida"
        )
        assert id1 == id2
        
        # Diferentes calles
        id3 = transformer._get_or_create_calle(
            "Rivadavia",
            tipo_calle="calle"
        )
        assert id3 != id1
    
    def test_determine_is_operational(self, db_session):
        """Debe determinar si segmento es operativo."""
        transformer = MartsTransformer(db_session)
        
        # Operativas
        assert transformer._determine_is_operational("ciclopista", None) == True
        assert transformer._determine_is_operational("ciclocarril", None) == True
        assert transformer._determine_is_operational("senda", None) == True
        
        # No operativas
        assert transformer._determine_is_operational("en_obra", None) == False
        assert transformer._determine_is_operational("proyectada", None) == False
        assert transformer._determine_is_operational("interrumpida", None) == False
        assert transformer._determine_is_operational(None, None) == False
    
    def test_transform_run_empty(self, db_session):
        """Transform sin datos válidos debe retornar skipped."""
        transformer = MartsTransformer(db_session)
        
        result = transformer.transform_run("nonexistent_run_id")
        
        assert result["status"] == "skipped"
        assert result["rows_processed"] == 0
        assert result["rows_loaded"] == 0


class TestDataIntegrity:
    """Tests de integridad de datos en marts."""
    
    def test_fact_table_requires_calle_id(self, db_session):
        """Tabla de hechos debe tener referencia a calle."""
        from app.models.marts import FactCicloviasSegments
        from sqlalchemy.exc import IntegrityError
        
        transformer = MartsTransformer(db_session)
        
        # Intentar crear hecho sin dim_calle_id (debe fallar)
        with pytest.raises(Exception):  # IntegrityError o similar
            fact = FactCicloviasSegments(
                dim_calle_id=None,  # FK requerido
                staging_id=1,
                run_id="test_run",
                length_km=1.0,
            )
            db_session.add(fact)
            db_session.commit()
    
    def test_fact_table_length_positive(self, db_session):
        """Length_km debe ser positivo si está presente."""
        transformer = MartsTransformer(db_session)
        
        # Crear calle válida
        calle_id = transformer._get_or_create_calle("Test Street")
        
        # Crear hecho con length negativa (debe fallar)
        from app.models.marts import FactCicloviasSegments
        with pytest.raises(Exception):
            fact = FactCicloviasSegments(
                dim_calle_id=calle_id,
                staging_id=1,
                run_id="test_run",
                length_km=-1.0,  # Invalid
            )
            db_session.add(fact)
            db_session.commit()


class TestSchemaChanges:
    """Tests que detectan cambios rompedores de schema."""
    
    def test_required_columns_in_raw_table(self, db_session):
        """Tabla raw debe tener columnas requeridas."""
        from app.models.etl import RawCiclovias
        from sqlalchemy import inspect
        
        mapper = inspect(RawCiclovias)
        columns = {col.name for col in mapper.columns}
        
        # Columnas críticas
        required = {"id", "run_id", "raw_data", "created_at"}
        assert required.issubset(columns), f"Faltan columnas: {required - columns}"
    
    def test_required_columns_in_staging_table(self, db_session):
        """Tabla staging debe tener columnas requeridas."""
        from app.models.etl import StagingCiclovias
        from sqlalchemy import inspect
        
        mapper = inspect(StagingCiclovias)
        columns = {col.name for col in mapper.columns}
        
        # Críticas
        required = {
            "id", "run_id", "raw_id", "nombre_normalized",
            "comuna_code", "is_valid", "validation_errors"
        }
        assert required.issubset(columns), f"Faltan columnas: {required - columns}"
    
    def test_required_columns_in_fact_table(self, db_session):
        """Tabla de hechos debe tener columnas requeridas."""
        from app.models.marts import FactCicloviasSegments
        from sqlalchemy import inspect
        
        mapper = inspect(FactCicloviasSegments)
        columns = {col.name for col in mapper.columns}
        
        # Críticas
        required = {
            "id", "dim_calle_id", "staging_id", "run_id",
            "length_km", "is_operational"
        }
        assert required.issubset(columns), f"Faltan columnas: {required - columns}"
    
    def test_fact_table_has_audit_fields(self, db_session):
        """Tabla de hechos debe tener campos de auditoría."""
        from app.models.marts import FactCicloviasSegments
        from sqlalchemy import inspect
        
        mapper = inspect(FactCicloviasSegments)
        columns = {col.name for col in mapper.columns}
        
        # Auditoría
        audit_fields = {"created_at", "updated_at"}
        assert audit_fields.issubset(columns), f"Faltan auditoría: {audit_fields - columns}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
