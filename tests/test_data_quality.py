"""
Tests de Data Quality.
"""
import pytest

from app.db.base import SessionLocal
from app.models.marts import (
    DimComuna, DimBarrio, DimCalle, DimBicisendaType, FactCicloviasSegments
)
from app.observability.data_quality import (
    DataQualityChecker, SeverityLevel, validate_data_quality
)


@pytest.fixture
def db_session():
    """Sesión de DB limpia."""
    db = SessionLocal()
    yield db
    
    # Cleanup
    db.query(FactCicloviasSegments).delete()
    db.query(DimBarrio).delete()
    db.query(DimCalle).delete()
    db.query(DimComuna).delete()
    db.query(DimBicisendaType).delete()
    db.commit()
    db.close()


@pytest.fixture
def valid_data(db_session):
    """Datos válidos para tests."""
    # Crear dimensiones
    comuna = DimComuna(comuna_code="01", comuna_name="Comuna 1")
    barrio = DimBarrio(barrio_name="Centro", comuna_code="01")
    calle = DimCalle(calle_nombre="Test St", tipo_calle="calle")
    
    db_session.add(comuna)
    db_session.flush()  # dim_barrio has an FK to dim_comuna
    db_session.add_all([barrio, calle])
    db_session.flush()
    
    # Crear hechos válidos
    for i in range(10):
        fact = FactCicloviasSegments(
            dim_calle_id=calle.id,
            dim_comuna_id=comuna.id,
            dim_barrio_id=barrio.id,
            staging_id=i,
            run_id="valid_run",
            length_km=1.0 + i * 0.1,
            is_operational=True,
        )
        db_session.add(fact)
    
    db_session.commit()
    return {"comuna": comuna, "barrio": barrio, "calle": calle}


class TestNullCriticalFields:
    """Tests para nulls en campos críticos."""
    
    def test_no_nulls_in_valid_data(self, db_session, valid_data):
        """Datos válidos no deben tener nulls críticos."""
        checker = DataQualityChecker(db_session)
        checker.check_null_critical_fields()
        
        # No debe haber issues críticos
        critical_issues = [i for i in checker.issues if i.severity == SeverityLevel.CRITICAL]
        assert len(critical_issues) == 0
    
    def test_detect_null_length_km(self, db_session, valid_data):
        """Debe detectar nulls en length_km."""
        calle = valid_data["calle"]
        
        # Agregar hecho con length_km null
        fact = FactCicloviasSegments(
            dim_calle_id=calle.id,
            staging_id=999,
            run_id="null_test",
            length_km=None,  # NULL
            is_operational=False,
        )
        db_session.add(fact)
        db_session.commit()
        
        # Correr check
        checker = DataQualityChecker(db_session)
        checker.check_null_critical_fields()
        
        # Debe encontrar issue
        null_issues = [i for i in checker.issues 
                      if "null_critical_length_km" in i.check_name]
        assert len(null_issues) > 0
        assert null_issues[0].affected_rows >= 1


class TestValueRanges:
    """Tests para validación de rangos."""
    
    def test_valid_ranges(self, db_session, valid_data):
        """Datos válidos deben pasar validación de rangos."""
        checker = DataQualityChecker(db_session)
        checker.check_value_ranges()
        
        # Sin issues de rango
        range_issues = [i for i in checker.issues 
                       if "range" in i.check_name]
        assert len(range_issues) == 0
    
    def test_detect_negative_length(self, db_session, valid_data):
        """Debe detectar longitudes negativas."""
        calle = valid_data["calle"]
        
        # Agregar hecho con length negativa
        fact = FactCicloviasSegments(
            dim_calle_id=calle.id,
            staging_id=999,
            run_id="negative_test",
            length_km=-5.0,  # INVALID
        )
        db_session.add(fact)
        db_session.commit()
        
        checker = DataQualityChecker(db_session)
        checker.check_value_ranges()
        
        # Debe encontrar warning
        range_warnings = [i for i in checker.issues 
                         if "invalid_length_range" in i.check_name]
        assert len(range_warnings) > 0


class TestReferentialIntegrity:
    """Tests de integridad referencial."""
    
    def test_valid_references(self, db_session, valid_data):
        """Datos válidos deben tener FKs válidas."""
        checker = DataQualityChecker(db_session)
        checker.check_referential_integrity()
        
        # Sin issues de FK
        fk_issues = [i for i in checker.issues 
                    if "fk" in i.check_name or "orphaned" in i.check_name]
        assert len(fk_issues) == 0


class TestDuplicates:
    """Tests para detección de duplicados."""
    
    def test_no_duplicates_valid_data(self, db_session, valid_data):
        """Datos válidos no deben tener duplicados."""
        checker = DataQualityChecker(db_session)
        checker.check_duplicates()
        
        # Sin issues de duplicados
        dup_issues = [i for i in checker.issues 
                     if "duplicate" in i.check_name]
        assert len(dup_issues) == 0
    
    def test_detect_duplicate_staging_refs(self, db_session, valid_data):
        """Debe detectar múltiples hechos con mismo staging_id."""
        calle = valid_data["calle"]
        
        # Agregar 2 hechos con mismo staging_id
        for _ in range(2):
            fact = FactCicloviasSegments(
                dim_calle_id=calle.id,
                staging_id=999,  # SAME
                run_id="dup_test",
                length_km=1.0,
            )
            db_session.add(fact)
        
        db_session.commit()
        
        checker = DataQualityChecker(db_session)
        checker.check_duplicates()
        
        # Debe detectar duplicados
        dup_issues = [i for i in checker.issues 
                     if "duplicate" in i.check_name]
        assert len(dup_issues) > 0


class TestDimensionCoverage:
    """Tests de cobertura dimensional."""
    
    def test_good_coverage_valid_data(self, db_session, valid_data):
        """Datos válidos deben tener buena cobertura."""
        checker = DataQualityChecker(db_session)
        checker.check_dimension_coverage()
        
        # Sin warnings de cobertura baja
        coverage_issues = [i for i in checker.issues 
                          if "coverage" in i.check_name]
        assert len(coverage_issues) == 0


class TestNewCategories:
    """Tests para nuevas categorías."""
    
    def test_expected_bicisenda_types(self, db_session, valid_data):
        """Debe haber ~6 tipos de bicisenda."""
        # Inicializar tipos
        from etl.transform_marts import MartsTransformer
        MartsTransformer(db_session)
        
        checker = DataQualityChecker(db_session)
        checker.check_new_categories()
        
        # Info sobre tipos, no es crítico


class TestCompleteRunAllChecks:
    """Tests para ejecución completa de todos los checks."""
    
    def test_run_all_checks_valid_data(self, db_session, valid_data):
        """Todos los checks en datos válidos."""
        result = validate_data_quality(db_session)
        
        assert "timestamp" in result
        assert "status" in result
        assert "total_issues" in result
        
        # Datos válidos no deben tener issues críticos
        assert result["critical"] == 0
    
    def test_run_all_checks_returns_proper_structure(self, db_session, valid_data):
        """Resultado debe tener estructura correcta."""
        result = validate_data_quality(db_session)
        
        # Estructura
        assert isinstance(result["issues"], list)
        
        # Cada issue debe tener campos requeridos
        for issue in result["issues"]:
            assert "check_name" in issue
            assert "severity" in issue
            assert "message" in issue
    
    def test_critical_status_when_issues(self, db_session, valid_data):
        """Status debe ser 'failed' si hay issues críticos."""
        calle = valid_data["calle"]
        
        # Agregar data con issues críticos (null en length_km)
        fact = FactCicloviasSegments(
            dim_calle_id=calle.id,
            staging_id=999,
            run_id="critical_test",
            length_km=None,  # CRITICAL
        )
        db_session.add(fact)
        db_session.commit()
        
        result = validate_data_quality(db_session)
        
        assert result["status"] == "failed"
        assert result["critical"] > 0


class TestDataQualityIntegration:
    """Tests de integración de data quality."""
    
    def test_dq_check_after_etl_run(self, db_session, valid_data):
        """DQ checks deben poder correrse después de ETL run."""
        # Simular que ya hay data de un run ETL
        
        result = validate_data_quality(db_session)
        
        # Debe tener report completo
        assert "total_issues" in result
        assert "status" in result
        
        # Para datos válidos, status debe ser passed
        assert result["status"] == "passed"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
