#!/usr/bin/env python
"""
Test script para ETAPA 4 - API REST
Prueba todos los endpoints con filtros, paginación y ordenamiento
"""
import requests
import json
from datetime import datetime
from typing import Any, Dict, List

# Color codes para terminal
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

BASE_URL = "http://localhost:8000/api/v1"
TIMEOUT = 10


def print_header(text: str):
    """Imprime un header."""
    print(f"\n{BOLD}{BLUE}{'='*80}{RESET}")
    print(f"{BOLD}{BLUE}{text:^80}{RESET}")
    print(f"{BOLD}{BLUE}{'='*80}{RESET}\n")


def print_test(test_name: str, passed: bool, details: str = ""):
    """Imprime resultado de test."""
    status = f"{GREEN}✓ PASS{RESET}" if passed else f"{RED}✗ FAIL{RESET}"
    print(f"  {status}  {test_name}")
    if details:
        print(f"         {YELLOW}{details}{RESET}")


def make_request(method: str, endpoint: str, params: Dict[str, Any] = None) -> tuple:
    """Realiza una request HTTP."""
    url = f"{BASE_URL}{endpoint}"
    try:
        if method.upper() == "GET":
            response = requests.get(url, params=params, timeout=TIMEOUT)
        else:
            response = requests.post(url, json=params, timeout=TIMEOUT)
        
        return response.status_code, response.json()
    except Exception as e:
        return None, {"error": str(e)}


def test_health():
    """Test health check."""
    print_header("🏥 HEALTH CHECK")
    
    status, data = make_request("GET", "/health")
    passed = status == 200 and data.get("status") == "healthy"
    print_test("Health check", passed, f"Status: {status}")


def test_pregunta_1():
    """Test Pregunta 1: Desigualdad territorial."""
    print_header("❓ PREGUNTA 1: Desigualdad Territorial")
    
    # Test básico
    status, data = make_request("GET", "/analytics/preguntas/1/desigualdad-territorial")
    passed = status == 200 and "comunas" in data
    print_test("Consulta básica", passed, f"Status: {status}, Comunas: {data.get('cantidad_comunas', 0)}")
    
    # Test con filtro by_comuna_id
    status, data = make_request(
        "GET", 
        "/analytics/preguntas/1/desigualdad-territorial",
        {"by_comuna_id": 1}
    )
    passed = status == 200 and data.get("cantidad_comunas") <= 1
    print_test("Filtro by_comuna_id", passed, f"Comunas encontradas: {data.get('cantidad_comunas', 0)}")
    
    # Test con ordenamiento
    status, data = make_request(
        "GET",
        "/analytics/preguntas/1/desigualdad-territorial",
        {
            "limit": 5,
            "order_by": "total_length_km",
            "order_direction": "desc"
        }
    )
    passed = status == 200 and len(data.get("comunas", [])) > 0
    if passed and len(data["comunas"]) > 1:
        km1 = data["comunas"][0].get("total_length_km", 0)
        km2 = data["comunas"][1].get("total_length_km", 0)
        passed = km1 >= km2
    print_test("Ordenamiento DESC", passed, f"Top comuna: {data['comunas'][0]['comuna_name'] if data.get('comunas') else 'N/A'}")
    
    # Test paginación
    status, data = make_request(
        "GET",
        "/analytics/preguntas/1/desigualdad-territorial",
        {"limit": 3, "offset": 0}
    )
    passed = status == 200 and len(data.get("comunas", [])) <= 3
    print_test("Paginación (limit=3)", passed, f"Items retornados: {len(data.get('comunas', []))}")


def test_pregunta_2():
    """Test Pregunta 2: Barrios con peor acceso."""
    print_header("❓ PREGUNTA 2: Barrios con Peor Acceso")
    
    # Test básico
    status, data = make_request("GET", "/analytics/preguntas/2/barrios-peor-acceso")
    passed = status == 200 and "barrios" in data
    print_test("Consulta básica", passed, f"Status: {status}, Barrios: {data.get('cantidad_barrios', 0)}")
    
    # Test filtro by_comuna_id
    status, data = make_request(
        "GET",
        "/analytics/preguntas/2/barrios-peor-acceso",
        {"by_comuna_id": 15}
    )
    passed = status == 200
    print_test("Filtro by_comuna_id", passed, f"Barrios Comuna 15: {data.get('cantidad_barrios', 0)}")
    
    # Test búsqueda por nombre
    status, data = make_request(
        "GET",
        "/analytics/preguntas/2/barrios-peor-acceso",
        {"by_barrio_name": "Versalles"}
    )
    passed = status == 200 and (
        data.get("cantidad_barrios", 0) == 0 or 
        "Versalles" in str(data.get("barrios", []))
    )
    print_test("Búsqueda por nombre (Versalles)", passed, f"Encontrados: {data.get('cantidad_barrios', 0)}")


def test_pregunta_3():
    """Test Pregunta 3: Estado de la red."""
    print_header("❓ PREGUNTA 3: Estado de la Red")
    
    # Test básico
    status, data = make_request("GET", "/analytics/preguntas/3/estado-red")
    passed = status == 200 and "desglose" in data
    print_test("Consulta básica", passed, f"Status: {status}, Total km: {data.get('total_length_km', 0)}")
    
    # Test con filtro
    status, data = make_request(
        "GET",
        "/analytics/preguntas/3/estado-red",
        {"by_tipo_bicisenda": "ciclopista"}
    )
    passed = status == 200
    print_test("Filtro by_tipo_bicisenda", passed, f"Status: {status}")


def test_pregunta_4():
    """Test Pregunta 4: Continuidad de red."""
    print_header("❓ PREGUNTA 4: Continuidad de la Red")
    
    status, data = make_request("GET", "/analytics/preguntas/4/continuidad-red")
    passed = status == 200 and "categorias" in data
    print_test("Consulta básica", passed, f"Status: {status}, Categorías: {len(data.get('categorias', []))}")


def test_pregunta_5():
    """Test Pregunta 5: Tipo de calle."""
    print_header("❓ PREGUNTA 5: Tipo de Calle")
    
    status, data = make_request("GET", "/analytics/preguntas/5/tipo-calle-ciclovias")
    passed = status == 200 and "tipos_calle" in data
    print_test("Consulta básica", passed, f"Status: {status}, Tipos: {data.get('cantidad_tipos', 0)}")


def test_pregunta_6():
    """Test Pregunta 6: Riesgo por sentido."""
    print_header("❓ PREGUNTA 6: Riesgo por Sentido")
    
    status, data = make_request("GET", "/analytics/preguntas/6/riesgo-sentido")
    passed = status == 200 and "sentidos" in data
    print_test("Consulta básica", passed, f"Status: {status}, Sentidos: {len(data.get('sentidos', []))}")


def test_pregunta_7():
    """Test Pregunta 7: Lado de ciclovías."""
    print_header("❓ PREGUNTA 7: Lado de Ciclovías")
    
    status, data = make_request("GET", "/analytics/preguntas/7/lado-ciclovias")
    passed = status == 200 and "distribucion" in data
    print_test("Consulta básica", passed, f"Status: {status}, Items: {data.get('total_analizado', 0)}")


def test_pregunta_8():
    """Test Pregunta 8: Integración TP."""
    print_header("❓ PREGUNTA 8: Integración Transporte Pesado")
    
    status, data = make_request("GET", "/analytics/preguntas/8/integracion-tp")
    passed = status == 200 and "datos" in data
    print_test("Consulta básica", passed, f"Status: {status}, Categorías: {len(data.get('datos', []))}")


def test_pregunta_9():
    """Test Pregunta 9: Evolución histórica."""
    print_header("❓ PREGUNTA 9: Evolución Histórica")
    
    status, data = make_request("GET", "/analytics/preguntas/9/evolucion-historica")
    passed = status == 200 and "evolucion" in data
    print_test("Consulta básica", passed, f"Status: {status}, Años: {len(data.get('evolucion', []))}")


def test_pregunta_10():
    """Test Pregunta 10: Calles con alta densidad."""
    print_header("❓ PREGUNTA 10: Calles con Alta Densidad")
    
    # Test básico
    status, data = make_request("GET", "/analytics/preguntas/10/calles-alta-densidad")
    passed = status == 200 and "top_calles" in data
    print_test("Consulta básica", passed, f"Status: {status}, Calles: {data.get('cantidad_calles', 0)}")
    
    # Test con paginación
    status, data = make_request(
        "GET",
        "/analytics/preguntas/10/calles-alta-densidad",
        {"limit": 10, "offset": 0}
    )
    passed = status == 200 and len(data.get("top_calles", [])) <= 10
    print_test("Paginación (limit=10)", passed, f"Items: {len(data.get('top_calles', []))}")
    
    # Test búsqueda de calle
    status, data = make_request(
        "GET",
        "/analytics/preguntas/10/calles-alta-densidad",
        {"by_calle_nombre": "Libertador"}
    )
    passed = status == 200 and (
        data.get("cantidad_calles", 0) == 0 or 
        "Libertador" in str(data.get("top_calles", []))
    )
    print_test("Búsqueda por nombre (Libertador)", passed, f"Encontradas: {data.get('cantidad_calles', 0)}")


def test_resumen():
    """Test resumen ejecutivo."""
    print_header("📊 RESUMEN EJECUTIVO")
    
    status, data = make_request("GET", "/analytics/resumen")
    passed = status == 200 and "total_segmentos" in data
    
    if passed:
        print(f"\n{BOLD}Métricas:${RESET}")
        print(f"  • Total segmentos: {data.get('total_segmentos', 0)}")
        print(f"  • Total km: {data.get('total_km', 0)}")
        print(f"  • Comunas: {data.get('total_comunas', 0)}")
        print(f"  • Barrios: {data.get('total_barrios', 0)}")
        print(f"  • Calles: {data.get('total_calles', 0)}")
        print(f"  • Tasa operatividad: {data.get('tasa_operatividad_pct', 0)}%")
    
    print_test("Resumen ejecutivo", passed, f"Status: {status}")


def main():
    """Main test runner."""
    print(f"\n{BOLD}{BLUE}╔════════════════════════════════════════════════════════════════════════════════╗{RESET}")
    print(f"{BOLD}{BLUE}║ ETAPA 4 - API REST (DRF-like) - Test Suite                                      ║{RESET}")
    print(f"{BOLD}{BLUE}╚════════════════════════════════════════════════════════════════════════════════╝{RESET}\n")
    
    print(f"Base URL: {BOLD}{BASE_URL}{RESET}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    try:
        test_health()
        test_pregunta_1()
        test_pregunta_2()
        test_pregunta_3()
        test_pregunta_4()
        test_pregunta_5()
        test_pregunta_6()
        test_pregunta_7()
        test_pregunta_8()
        test_pregunta_9()
        test_pregunta_10()
        test_resumen()
        
        print_header("✅ Test Suite Completed")
        print(f"{GREEN}Todos los tests realizados. Ver resultados arriba.{RESET}\n")
        
    except KeyboardInterrupt:
        print(f"\n\n{RED}Test interrumpido por usuario.{RESET}\n")
    except Exception as e:
        print(f"\n\n{RED}Error inesperado: {e}{RESET}\n")


if __name__ == "__main__":
    main()
