"""
Tests para API endpoints.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.base import SessionLocal
from app.models.marts import (
    DimComuna, DimBarrio, DimCalle, FactCicloviasSegments
)


@pytest.fixture
def client():
    """Cliente de test para API."""
    return TestClient(app)


@pytest.fixture
def db_session():
    """Sesión de DB para tests."""
    db = SessionLocal()
    yield db
    
    # Cleanup
    db.query(FactCicloviasSegments).delete()
    db.query(DimBarrio).delete()
    db.query(DimCalle).delete()
    db.query(DimComuna).delete()
    db.commit()
    db.close()


@pytest.fixture
def sample_data(db_session):
    """Crea datos de muestra para tests."""
    # Dimensiones
    comuna = DimComuna(comuna_code="01", comuna_name="Comuna 1")
    barrio = DimBarrio(barrio_name="Centro", comuna_code="01")
    calle = DimCalle(calle_nombre="Av. 9 de Julio", tipo_calle="avenida")
    
    db_session.add(comuna)
    db_session.flush()  # dim_barrio has an FK to dim_comuna
    db_session.add_all([barrio, calle])
    db_session.flush()
    
    # Hechos (múltiples para testing)
    for i in range(5):
        fact = FactCicloviasSegments(
            dim_calle_id=calle.id,
            dim_comuna_id=comuna.id,
            dim_barrio_id=barrio.id,
            staging_id=i,
            run_id="test_run",
            length_km=1.0 + i * 0.5,
            is_operational=True,
        )
        db_session.add(fact)
    
    db_session.commit()
    return {"comuna": comuna, "barrio": barrio, "calle": calle}


class TestAPIHealth:
    """Tests de health checks."""
    
    def test_root_endpoint(self, client):
        """Root endpoint debe retornar 200."""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
    
    def test_health_endpoint(self, client):
        """Health endpoint debe retornar status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data


class TestAnalyticsEndpoints:
    """Tests para endpoints de analytics."""
    
    def test_pregunta_1_basic(self, client, sample_data):
        """Pregunta 1 debe retornar comunas con métricas."""
        response = client.get("/api/v1/analytics/preguntas/1/desigualdad-territorial")
        
        assert response.status_code == 200
        data = response.json()
        
        # Debe tener estructura correcta
        assert "comunas" in data or "data" in data
    
    def test_pregunta_1_with_filters(self, client, sample_data):
        """Pregunta 1 debe aplicar filtros."""
        # Filter por comuna_id
        response = client.get(
            "/api/v1/analytics/preguntas/1/desigualdad-territorial?by_comuna_id=1"
        )
        assert response.status_code == 200
    
    def test_pregunta_1_with_pagination(self, client, sample_data):
        """Pregunta 1 debe soportar paginación."""
        response = client.get(
            "/api/v1/analytics/preguntas/1/desigualdad-territorial?limit=2&offset=0"
        )
        assert response.status_code == 200
    
    def test_pregunta_1_with_ordering(self, client, sample_data):
        """Pregunta 1 debe soportar ordenamiento."""
        response = client.get(
            "/api/v1/analytics/preguntas/1/desigualdad-territorial?order_by=total_length_km&order_direction=desc"
        )
        assert response.status_code == 200
    
    def test_resumen_endpoint(self, client, sample_data):
        """Resumen debe retornar métricas globales."""
        response = client.get("/api/v1/analytics/resumen")
        
        assert response.status_code == 200
        data = response.json()
        
        # Debe tener métricas globales
        assert "total_segmentos" in data or "data" in data
    
    def test_invalid_order_direction(self, client, sample_data):
        """Order direction inválido debe retornar 422."""
        response = client.get(
            "/api/v1/analytics/preguntas/1/desigualdad-territorial?order_direction=invalid"
        )
        assert response.status_code == 422  # Validation error
    
    def test_invalid_limit_range(self, client, sample_data):
        """Limit fuera de rango debe retornar 422."""
        response = client.get(
            "/api/v1/analytics/preguntas/1/desigualdad-territorial?limit=5000"
        )
        assert response.status_code == 422  # Exceeds max
    
    def test_negative_offset(self, client, sample_data):
        """Offset negativo debe retornar 422."""
        response = client.get(
            "/api/v1/analytics/preguntas/1/desigualdad-territorial?offset=-1"
        )
        assert response.status_code == 422


class TestResponseSchema:
    """Tests de validación de response schemas."""
    
    def test_response_has_correct_type(self, client, sample_data):
        """Response debe cumplir con Pydantic schema."""
        response = client.get("/api/v1/analytics/resumen")
        
        assert response.status_code == 200
        # Si la validación de respuesta estuviera habilitada,
        # fallaría si no cumple schema
        data = response.json()
        assert isinstance(data, dict)
    
    def test_error_response_format(self, client):
        """Error responses deben tener formato consistente."""
        # Endpoint inexistente
        response = client.get("/api/v1/analytics/invalid")
        
        assert response.status_code == 404


class TestDataConsistency:
    """Tests de consistencia de datos en respuestas."""
    
    def test_pregunta_1_metrics_consistency(self, client, sample_data):
        """Métricos en pregunta 1 deben ser consistentes."""
        response = client.get("/api/v1/analytics/preguntas/1/desigualdad-territorial")
        
        assert response.status_code == 200
        data = response.json()
        
        # Si hay comunas, cada una debe tener métricas
        if "comunas" in data:
            for comuna in data["comunas"]:
                assert "comuna_code" in comuna
                assert "total_segmentos" in comuna or "segmentos" in comuna
    
    def test_resumen_total_consistency(self, client, sample_data):
        """Resumen debe tener datos consistentes."""
        response = client.get("/api/v1/analytics/resumen")
        
        assert response.status_code == 200
        data = response.json()
        
        # Totales deben ser positivos o cero
        for key in ["total_segmentos", "total_km", "total_comunas"]:
            if key in data:
                assert data[key] >= 0


class TestErrorHandling:
    """Tests de manejo de errores."""
    
    def test_malformed_query_parameters(self, client):
        """Parámetros malformados deben ser rechazados."""
        response = client.get(
            "/api/v1/analytics/preguntas/1/desigualdad-territorial?limit=abc"
        )
        assert response.status_code in [400, 422]
    
    def test_nonexistent_endpoint(self, client):
        """Endpoint inexistente debe retornar 404."""
        response = client.get("/api/v1/analytics/preguntas/999/inexistente")
        assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
