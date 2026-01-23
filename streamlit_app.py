"""
Streamlit Demo - Ciclovías CABA API Consumer
Aplicación interactiva para explorar datos de ciclovías.
"""

import os
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ============================================================================
# CONFIG
# ============================================================================

st.set_page_config(
    page_title="Ciclovías CABA - Dashboard",
    page_icon="🚴",
    layout="wide",
    initial_sidebar_state="expanded"
)

DEFAULT_API_BASE = os.getenv("API_BASE", "http://localhost:8000/api/v1")
st.session_state.update({
    "api_timeout": 5,
    "theme": "dark",
    "api_base": DEFAULT_API_BASE,
})

# ============================================================================
# HELPERS
# ============================================================================

@st.cache_data(ttl=300)  # Cache 5 minutos
def fetch_resumen():
    """Obtener resumen ejecutivo"""
    try:
        resp = requests.get(f"{st.session_state.api_base}/analytics/resumen", timeout=st.session_state.api_timeout)
        return resp.json() if resp.status_code == 200 else None
    except Exception as e:
        st.error(f"Error fetching resumen: {str(e)}")
        return None

@st.cache_data(ttl=300)
def fetch_pregunta(pregunta_num, limit=50):
    """Obtener datos de una pregunta específica"""
    try:
        # Map de preguntas a endpoints
        endpoints = {
            1: "desigualdad-territorial",
            2: "barrios-peor-acceso",
            3: "estado-red",
            4: "continuidad-red",
            5: "tipo-calle-ciclovias",
            6: "riesgo-sentido",
            7: "lado-ciclovias",
            8: "integracion-tp",
            9: "evolucion-historica",
            10: "calles-alta-densidad"
        }
        
        endpoint = endpoints.get(pregunta_num, "desigualdad-territorial")
        url = f"{st.session_state.api_base}/analytics/preguntas/{pregunta_num}/{endpoint}?limit={limit}"
        resp = requests.get(url, timeout=st.session_state.api_timeout)
        return resp.json() if resp.status_code == 200 else None
    except Exception as e:
        st.error(f"Error fetching pregunta {pregunta_num}: {str(e)}")
        return None

@st.cache_data(ttl=300)
def fetch_health():
    """Obtener health status"""
    try:
        base = st.session_state.api_base
        if base.endswith("/api/v1"):
            base = base[:-7]
        resp = requests.get(f"{base}/health", timeout=st.session_state.api_timeout)
        return resp.json() if resp.status_code == 200 else None
    except:
        return None

def render_compact(data):
    """Render compacto sin JSON crudo para análisis comparativo."""
    if not data:
        st.info("Sin datos para mostrar.")
        return

    if isinstance(data, dict):
        # KPIs relevantes si vienen en el payload
        kpi_defs = [
            ("total_segmentos", "Total segmentos", "{:,}"),
            ("total_length_km", "Km totales", "{:,.2f}"),
            ("km_operativos", "Km operativos", "{:,.2f}"),
            ("tasa_operatividad_pct", "Operatividad", "{:,.1f}%"),
            ("total_analizado", "Total analizado", "{:,}"),
            ("cantidad_comunas", "Cantidad comunas", "{:,}"),
            ("cantidad_barrios", "Cantidad barrios", "{:,}"),
            ("cantidad_tipos", "Cantidad tipos", "{:,}"),
            ("cantidad_calles", "Cantidad calles", "{:,}"),
        ]
        kpis = [(k, label, fmt) for k, label, fmt in kpi_defs if k in data]
        if kpis:
            cols = st.columns(min(len(kpis), 4))
            for idx, (k, label, fmt) in enumerate(kpis[:4]):
                with cols[idx]:
                    try:
                        st.metric(label, fmt.format(data.get(k, 0)))
                    except Exception:
                        st.metric(label, data.get(k, 0))
            st.divider()

        list_keys = [
            "comunas",
            "barrios",
            "desglose",
            "categorias",
            "tipos_calle",
            "sentidos",
            "distribucion",
            "datos",
            "evolucion",
            "top_calles",
        ]
        for key in list_keys:
            if key in data and isinstance(data[key], list):
                df = pd.DataFrame(data[key])
                st.dataframe(df, use_container_width=True)
                return
        st.dataframe(pd.DataFrame([data]), use_container_width=True)
        return

    if isinstance(data, list):
        st.dataframe(pd.DataFrame(data), use_container_width=True)
        return

    st.write(data)

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.image("https://raw.githubusercontent.com/streamlit/streamlit/develop/docs/static/img/streamlit_logo_secondary_colormark_darktext.png", width=100)
    st.title("🚴 Ciclovías CABA")
    
    st.divider()
    
    # Status
    health = fetch_health()
    if health:
        st.success(f"✅ API Online", icon="🟢")
        st.caption(f"Status: {health.get('status', 'unknown').upper()}")
    else:
        st.error("❌ API Offline", icon="🔴")
        st.caption("No se pudo conectar a la API")
    
    st.divider()
    
    # Navigation
    page = st.radio(
        "📊 Seleccionar vista:",
        ["📈 Resumen", "❓ Preguntas", "📊 Análisis Comparativo", "💻 API Explorer"],
        label_visibility="collapsed"
    )
    
    st.divider()
    
    # Settings
    st.subheader("⚙️ Configuración")
    st.session_state.api_base = st.text_input("API Base URL", st.session_state.api_base)
    st.session_state.api_timeout = st.slider("Timeout API (seg)", 1, 10, 5)
    
    st.divider()
    
    # About
    st.subheader("ℹ️ Acerca de")
    st.caption("""
    **Ciclovías CABA v1.0**
    
    Plataforma de análisis de infraestructura ciclística en CABA.
    
    - **Data**: 8,292 segmentos
    - **Comunas**: 15
    - **Barrios**: 46
    - **Última actualización**: 22 Enero 2025
    """)
    
    st.divider()
    st.caption("🔗 [Docs](https://github.com/Mrcipo/ciclovias-caba-analisis) | [GitHub](https://github.com/Mrcipo)")

# ============================================================================
# PAGE: RESUMEN
# ============================================================================

if page == "📈 Resumen":
    st.header("📈 Resumen Ejecutivo")
    
    resumen = fetch_resumen()
    
    if resumen:
        # KPIs
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "📍 Total Segmentos",
                f"{resumen.get('total_segmentos', 0):,}",
                delta="Ciclovías en CABA"
            )
        
        with col2:
            st.metric(
                "🛣️ Kilómetros",
                f"{resumen.get('total_km', 0):,.0f}",
                delta="km totales"
            )
        
        with col3:
            st.metric(
                "🏘️ Comunas",
                resumen.get('total_comunas', 0),
                delta="áreas administrativas"
            )
        
        with col4:
            st.metric(
                "🏢 Barrios",
                resumen.get('total_barrios', 0),
                delta="barrios cubiertos"
            )
        
        st.divider()
        
        # Descripción
        st.subheader("📝 Descripción")
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"""
            ### Cobertura
            - **Total de segmentos**: {resumen.get('total_segmentos', 0):,}
            - **Kilómetros totales**: {resumen.get('total_km', 0):,.2f} km
            - **Promedio por segmento**: {resumen.get('promedio_km_por_segmento', 0):.2f} km
            - **Calles involucradas**: {resumen.get('total_calles', 0)}
            """)
        
        with col2:
            st.write(f"""
            ### Estado
            - **Segmentos operacionales**: {resumen.get('segmentos_operacionales', 0)}
            - **Tasa operatividad**: {resumen.get('tasa_operatividad_pct', 0):.1f}%
            - **Estado general**: {resumen.get('estado_general', 'desconocido')}
            - **Actualización**: {resumen.get('fecha_ultima_actualizacion', 'No disponible')}
            """)
    else:
        st.error("No se pudo cargar el resumen")

# ============================================================================
# PAGE: PREGUNTAS
# ============================================================================

elif page == "❓ Preguntas":
    st.header("❓ Las 10 Preguntas Clave")
    
    # Selector de pregunta
    preguntas_map = {
        1: "¿Desigualdad territorial en cobertura?",
        2: "¿Qué barrios tienen peor acceso?",
        3: "¿Cómo es el estado de la red?",
        4: "¿Existe fragmentación en la red?",
        5: "¿Qué tipo de ciclovía predomina?",
        6: "¿Existe riesgo según sentido?",
        7: "¿Distribución lado izq/der?",
        8: "¿Integración con transporte pesado?",
        9: "¿Evolución histórica?",
        10: "¿Calles de mayor densidad?"
    }
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        pregunta_num = st.selectbox(
            "Seleccionar pregunta:",
            list(preguntas_map.keys()),
            format_func=lambda x: f"{x}. {preguntas_map[x]}"
        )
    
    with col2:
        limit = st.number_input("Limit:", min_value=1, max_value=100, value=10)
    
    st.divider()
    
    # Fetch data
    data = fetch_pregunta(pregunta_num, limit=limit)
    
    if data:
        # Show raw data
        st.subheader(f"Pregunta {pregunta_num}: {preguntas_map[pregunta_num]}")
        
        # Determinar qué campo mostrar según pregunta
        if pregunta_num == 1:
            if "comunas" in data:
                df = pd.DataFrame(data["comunas"])
                st.dataframe(df, use_container_width=True)
                
                # Gráfico
                st.subheader("📊 Visualización")
                # Determinar columnas robustamente
                x_col = next((c for c in ["name", "comuna_name", "comuna", "comuna_code"] if c in df.columns), None)
                y_col = "total_length_km" if "total_length_km" in df.columns else None
                if x_col and y_col:
                    fig = px.bar(
                        df,
                        x=x_col,
                        y=y_col,
                        title="Cobertura de ciclovías por Comuna",
                        labels={x_col: "Comuna", y_col: "Kilómetros"}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"No se pueden graficar las comunas: faltan columnas requeridas. Columnas disponibles: {list(df.columns)}")
        
        elif pregunta_num == 2:
            if "barrios" in data:
                df = pd.DataFrame(data["barrios"])
                st.dataframe(df, use_container_width=True)
                
                st.subheader("📊 Visualización")
                # Gráfico 1: Barrios por longitud promedio
                fig1 = px.bar(
                    df.sort_values("promedio_length_km"),
                    x="promedio_length_km",
                    y="barrio_name",
                    orientation="h",
                    title="Barrios: Longitud Promedio de Ciclovías (Peor Acceso)",
                    labels={"promedio_length_km": "Longitud Promedio (km)", "barrio_name": "Barrio"},
                    color="total_length_km",
                    color_continuous_scale="RdYlGn_r"
                )
                fig1.update_yaxes(automargin=True)
                st.plotly_chart(fig1, use_container_width=True)
                
                # Gráfico 2: Scatter de Cobertura vs Segmentos
                fig2 = px.scatter(
                    df,
                    x="total_segmentos",
                    y="total_length_km",
                    size="promedio_length_km",
                    hover_name="barrio_name",
                    title="Barrios: Segmentos vs Longitud Total",
                    labels={"total_segmentos": "Cantidad de Segmentos", "total_length_km": "Longitud Total (km)"},
                    color="promedio_length_km",
                    color_continuous_scale="Viridis"
                )
                st.plotly_chart(fig2, use_container_width=True)
        
        elif pregunta_num == 3:
            st.subheader("📌 Resumen ejecutivo")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total segmentos", f"{data.get('total_segmentos', 0):,}")
            with col2:
                st.metric("Km totales", f"{data.get('total_length_km', 0):,.2f}")
            with col3:
                st.metric("Km operativos", f"{data.get('km_operativos', 0):,.2f}")
            with col4:
                st.metric("Operatividad", f"{data.get('tasa_operatividad_pct', 0):.1f}%")

            st.divider()

            desglose = data.get("desglose", [])
            if desglose:
                df = pd.DataFrame(desglose)

                st.subheader("📋 Desglose por tipo de ciclovía")
                st.dataframe(
                    df,
                    use_container_width=True,
                    column_config={
                        "bicisenda_type_id": st.column_config.NumberColumn("ID"),
                        "type_name": st.column_config.TextColumn("Tipo"),
                        "type_code": st.column_config.TextColumn("Código"),
                        "total_segmentos": st.column_config.NumberColumn("Segmentos"),
                        "total_length_km": st.column_config.NumberColumn("Km totales", format="%.2f"),
                        "length_km_operativos": st.column_config.NumberColumn("Km operativos", format="%.2f"),
                        "tasa_operatividad_km_pct": st.column_config.NumberColumn("Operatividad (%)", format="%.1f"),
                    },
                )

                st.subheader("📊 Visualización")
                plot_cols = {"type_name", "total_length_km", "length_km_operativos"}
                if plot_cols.issubset(df.columns):
                    df_plot = df[["type_name", "total_length_km", "length_km_operativos"]].melt(
                        id_vars="type_name",
                        var_name="metric",
                        value_name="km",
                    )
                    df_plot["metric"] = df_plot["metric"].map({
                        "total_length_km": "Km totales",
                        "length_km_operativos": "Km operativos",
                    })
                    fig = px.bar(
                        df_plot,
                        x="type_name",
                        y="km",
                        color="metric",
                        barmode="group",
                        title="Km totales vs Km operativos por tipo",
                        labels={"type_name": "Tipo", "km": "Km", "metric": "Métrica"},
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"No se puede graficar el desglose: columnas disponibles: {list(df.columns)}")
            else:
                st.info("No hay desglose disponible para mostrar.")

        elif pregunta_num == 5:
            if "tipos_calle" in data:
                df = pd.DataFrame(data["tipos_calle"])
                st.dataframe(df, use_container_width=True)
                
                st.subheader("📊 Visualización")
                fig = px.pie(
                    df,
                    values="cantidad_segmentos",
                    names="tipo_calle",
                    title="Distribución por Tipo de Ciclovía"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        elif pregunta_num == 10:
            if "top_calles" in data:
                df = pd.DataFrame(data["top_calles"]).head(15)
                st.dataframe(df, use_container_width=True)
                
                st.subheader("📊 Visualización (Top 15)")
                x_col = "total_length_km" if "total_length_km" in df.columns else next((c for c in ["length_km", "km"] if c in df.columns), None)
                y_col = next((c for c in ["calle_nombre", "nombre", "name", "calle", "street_name"] if c in df.columns), None)
                if x_col and y_col:
                    fig = px.bar(
                        df,
                        x=x_col,
                        y=y_col,
                        orientation="h",
                        title="Top 15 Calles por Cobertura",
                        labels={y_col: "Calle", x_col: "km"}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"No se pueden graficar top_calles: faltan columnas requeridas. Columnas disponibles: {list(df.columns)}")

        elif pregunta_num == 4:
            categorias = data.get("categorias", [])
            if categorias:
                df = pd.DataFrame(categorias)
                st.subheader("📋 Categorías de continuidad")
                st.dataframe(df, use_container_width=True)

                st.subheader("📊 Visualización")
                if {"categoria_longitud", "total_length_km"}.issubset(df.columns):
                    fig = px.bar(
                        df,
                        x="categoria_longitud",
                        y="total_length_km",
                        title="Longitud total por categoría",
                        labels={"categoria_longitud": "Categoría", "total_length_km": "Km"},
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"No se puede graficar continuidad: columnas disponibles: {list(df.columns)}")
            else:
                st.info("No hay categorías disponibles para mostrar.")

        elif pregunta_num == 6:
            sentidos = data.get("sentidos", [])
            if sentidos:
                df = pd.DataFrame(sentidos)
                st.subheader("📋 Riesgo por sentido")
                st.dataframe(df, use_container_width=True)

                st.subheader("📊 Visualización")
                if {"sentido", "tasa_conflicto_con_tp_pct"}.issubset(df.columns):
                    fig = px.bar(
                        df,
                        x="sentido",
                        y="tasa_conflicto_con_tp_pct",
                        title="Tasa de conflicto con transporte pesado (%)",
                        labels={"sentido": "Sentido", "tasa_conflicto_con_tp_pct": "Tasa (%)"},
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"No se puede graficar riesgo por sentido: columnas disponibles: {list(df.columns)}")
            else:
                st.info("No hay datos de sentido para mostrar.")

        elif pregunta_num == 7:
            distribucion = data.get("distribucion", [])
            if distribucion:
                st.subheader("📌 Resumen")
                st.metric("Total analizado", f"{data.get('total_analizado', 0):,}")

                df = pd.DataFrame(distribucion)
                st.subheader("📋 Distribución por lado")
                st.dataframe(df, use_container_width=True)

                st.subheader("📊 Visualización")
                if {"sentido", "lado_ciclo", "pct_distribucion"}.issubset(df.columns):
                    fig = px.bar(
                        df,
                        x="sentido",
                        y="pct_distribucion",
                        color="lado_ciclo",
                        barmode="stack",
                        title="Distribución por lado y sentido (%)",
                        labels={"sentido": "Sentido", "pct_distribucion": "Distribución (%)", "lado_ciclo": "Lado"},
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"No se puede graficar distribución: columnas disponibles: {list(df.columns)}")
            else:
                st.info("No hay distribución disponible para mostrar.")

        elif pregunta_num == 8:
            datos = data.get("datos", [])
            if datos:
                df = pd.DataFrame(datos)
                st.subheader("📋 Integración con transporte pesado")
                st.dataframe(df, use_container_width=True)

                st.subheader("📊 Visualización")
                if {"categoria_integracion", "pct_segmentos"}.issubset(df.columns):
                    fig = px.pie(
                        df,
                        names="categoria_integracion",
                        values="pct_segmentos",
                        title="Distribución de segmentos por integración",
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"No se puede graficar integración TP: columnas disponibles: {list(df.columns)}")
            else:
                st.info("No hay datos de integración disponibles para mostrar.")

        elif pregunta_num == 9:
            evolucion = data.get("evolucion", [])
            if evolucion:
                df = pd.DataFrame(evolucion)
                st.subheader("📋 Evolución histórica")
                st.dataframe(df, use_container_width=True)

                st.subheader("📊 Visualización")
                if {"anio_construccion", "total_length_km"}.issubset(df.columns):
                    fig = px.line(
                        df.sort_values("anio_construccion"),
                        x="anio_construccion",
                        y="total_length_km",
                        markers=True,
                        title="Km construidos por año",
                        labels={"anio_construccion": "Año", "total_length_km": "Km"},
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"No se puede graficar evolución: columnas disponibles: {list(df.columns)}")
            else:
                st.info("No hay datos de evolución disponibles para mostrar.")
        
        else:
            # Mostrar JSON genérico
            st.json(data)
    else:
        st.error(f"No se pudo cargar pregunta {pregunta_num}")

# ============================================================================
# PAGE: ANÁLISIS COMPARATIVO
# ============================================================================

elif page == "📊 Análisis Comparativo":
    st.header("📊 Análisis Comparativo")
    
    preguntas_map = {
        1: "Desigualdad territorial en cobertura?",
        2: "Que barrios tienen peor acceso?",
        3: "Como es el estado de la red?",
        4: "Existe fragmentacion en la red?",
        5: "Que tipo de ciclovia predomina?",
        6: "Existe riesgo segun sentido?",
        7: "Distribucion lado izq/der?",
        8: "Integracion con transporte pesado?",
        9: "Evolucion historica?",
        10: "Calles de mayor densidad?"
    }

    col1, col2 = st.columns(2)
    
    with col1:
        p1 = st.selectbox(
            "Pregunta 1:",
            list(range(1, 11)),
            index=0,
            key="p1",
            format_func=lambda x: f"{x}. {preguntas_map[x]}",
        )
    
    with col2:
        p2 = st.selectbox(
            "Pregunta 2:",
            list(range(1, 11)),
            index=4,
            key="p2",
            format_func=lambda x: f"{x}. {preguntas_map[x]}",
        )
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader(f"Pregunta {p1}")
        data1 = fetch_pregunta(p1, limit=5)
        if data1:
            render_compact(data1)
        else:
            st.error(f"Error cargando pregunta {p1}")
    
    with col2:
        st.subheader(f"Pregunta {p2}")
        data2 = fetch_pregunta(p2, limit=5)
        if data2:
            render_compact(data2)
        else:
            st.error(f"Error cargando pregunta {p2}")

# ============================================================================
# PAGE: API EXPLORER
# ============================================================================

elif page == "💻 API Explorer":
    st.header("💻 API Explorer")
    
    st.write("Herramienta para explorar endpoints de la API REST")
    
    st.divider()
    
    # Endpoint selector
    endpoint_map = {
        "Resumen": "/analytics/resumen",
        "Pregunta 1": "/analytics/preguntas/1/desigualdad-territorial",
        "Pregunta 2": "/analytics/preguntas/2/barrios-peor-acceso",
        "Pregunta 3": "/analytics/preguntas/3/estado-red",
        "Pregunta 4": "/analytics/preguntas/4/continuidad-red",
        "Pregunta 5": "/analytics/preguntas/5/tipo-calle-ciclovias",
        "Pregunta 6": "/analytics/preguntas/6/riesgo-sentido",
        "Pregunta 7": "/analytics/preguntas/7/lado-ciclovias",
        "Pregunta 8": "/analytics/preguntas/8/integracion-tp",
        "Pregunta 9": "/analytics/preguntas/9/evolucion-historica",
        "Pregunta 10": "/analytics/preguntas/10/calles-alta-densidad",
        "Health": "/health (localhost:8000)",
    }
    
    selected = st.selectbox(
        "Seleccionar endpoint:",
        list(endpoint_map.keys())
    )
    
    endpoint = endpoint_map[selected]
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.code(f"GET {endpoint}", language="http")
    
    with col2:
        if st.button("🚀 Ejecutar"):
            with st.spinner("Cargando..."):
                try:
                    if "health" in endpoint.lower():
                        base = st.session_state.api_base
                        if base.endswith("/api/v1"):
                            base = base[:-7]
                        url = f"{base}/health"
                    else:
                        url = f"{st.session_state.api_base}{endpoint}?limit=10"
                    
                    resp = requests.get(url, timeout=st.session_state.api_timeout)
                    
                    st.subheader("Response")
                    col_code, col_status = st.columns([3, 1])
                    
                    with col_status:
                        if resp.status_code == 200:
                            st.success(f"✅ {resp.status_code}")
                        else:
                            st.error(f"❌ {resp.status_code}")
                    
                    with col_code:
                        st.json(resp.json())
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    st.divider()
    
    # cURL equivalent
    st.subheader("📋 cURL equivalente")
    if "health" in endpoint.lower():
        base = st.session_state.api_base
        if base.endswith("/api/v1"):
            base = base[:-7]
        url = f"{base}/health"
    else:
        url = f"{st.session_state.api_base}{endpoint}?limit=10"
    
    st.code(f'curl -s "{url}" | jq .', language="bash")
    
    st.divider()
    
    # Documentation links
    st.subheader("📚 Documentación")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.link_button("📖 Swagger UI", "http://localhost:8000/api/v1/docs")
    
    with col2:
        st.link_button("📕 ReDoc", "http://localhost:8000/api/v1/redoc")
    
    with col3:
        st.link_button("🔗 OpenAPI JSON", "http://localhost:8000/api/v1/openapi.json")

# ============================================================================
# FOOTER
# ============================================================================

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.caption("🔗 [Docs](https://github.com/Mrcipo/ciclovias-caba-analisis)")

with col2:
    st.caption("📖 [README](https://github.com/Mrcipo/ciclovias-caba-analisis/blob/main/README.md)")

with col3:
    st.caption(f"⏰ Actualizado: {datetime.now().strftime('%H:%M:%S')}")
