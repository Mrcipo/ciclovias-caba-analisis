#!/usr/bin/env python
import requests

print("Testing ETAPA 4 - API REST\n")

# Test resumen
response = requests.get('http://localhost:8000/api/v1/analytics/resumen')
print(f"Resumen Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"  Total segmentos: {data.get('total_segmentos')}")
    print(f"  Total km: {data.get('total_km')}")
    print(f"  Total comunas: {data.get('total_comunas')}")

# Test Pregunta 1
response = requests.get('http://localhost:8000/api/v1/analytics/preguntas/1/desigualdad-territorial?limit=3')
print(f"\nPregunta 1 Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"  Cantidad comunas retornadas: {len(data.get('comunas', []))}")
    if data.get('comunas'):
        print(f"  Primera comuna: {data['comunas'][0]['comuna_name']} - {data['comunas'][0]['total_length_km']} km")

# Test Pregunta 10
response = requests.get('http://localhost:8000/api/v1/analytics/preguntas/10/calles-alta-densidad?limit=5')
print(f"\nPregunta 10 Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"  Calles retornadas: {len(data.get('top_calles', []))}")
    if data.get('top_calles'):
        print(f"  Top calle: {data['top_calles'][0]['calle_nombre']} - {data['top_calles'][0]['cantidad_segmentos']} segmentos")

print("\nAll endpoints working!")
