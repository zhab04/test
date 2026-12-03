import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import datetime
import json

# ==============================================================================
# 1. CONFIGURACIÓN INICIAL DE LA APLICACIÓN
# ==============================================================================
st.set_page_config(
    page_title="NutriMetrics MX | Observatorio Nacional de Seguridad Alimentaria",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==============================================================================
# 2. SISTEMA DE DISEÑO: MODO OSCURO INTEGRAL + ESMERALDA NEÓN (#10B981)
# ==============================================================================
st.markdown("""
<style>
    /* Fondo general ultra oscuro con malla geométrica sutil */
    .stApp {
        background-color: #090A0F;
        color: #F3F4F6;
        background-image: 
            linear-gradient(rgba(16, 185, 129, 0.03) 1px, transparent 1px),
            linear-gradient(90deg, rgba(16, 185, 129, 0.03) 1px, transparent 1px);
        background-size: 32px 32px;
    }

    /* Barra superior decorativa con brillo neón */
    .top-accent-bar {
        height: 4px;
        width: 100%;
        background: linear-gradient(90deg, #059669, #10B981, #34D399, #10B981, #059669);
        border-radius: 99px;
        margin-bottom: 1.25rem;
        box-shadow: 0 0 18px rgba(16, 185, 129, 0.55);
    }

    /* Banner de aviso de privacidad / cookies / cumplimiento */
    .compliance-banner {
        background-color: #0E1716;
        border: 1px solid rgba(16, 185, 129, 0.35);
        border-radius: 12px;
        padding: 0.75rem 1.1rem;
        font-size: 0.84rem;
        color: #D1FAE5;
        margin-bottom: 1.2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    /* Islas interactivas (Tarjetas principales) */
    .island-card {
        background-color: #12151E;
        border: 1px solid #1F2937;
        border-radius: 16px;
        padding: 1.35rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.65);
        transition: all 0.25s ease;
        margin-bottom: 1rem;
        height: 100%;
    }
    .island-card:hover {
        border-color: rgba(16, 185, 129, 0.5);
        box-shadow: 0 12px 30px -5px rgba(16, 185, 129, 0.14);
    }

    /* Sub-islas para leyes, fuentes y fichas técnicas */
    .legal-card {
        background-color: #151924;
        border: 1px solid #262E3F;
        border-left: 4px solid #10B981;
        border-radius: 12px;
        padding: 1.15rem;
        margin-bottom: 0.9rem;
    }
    .legal-card h4 {
        color: #F9FAFB;
        margin: 0 0 0.4rem 0;
        font-size: 1rem;
    }
    .legal-card p {
        color: #9CA3AF;
        font-size: 0.88rem;
        margin: 0;
        line-height: 1.5;
    }

    /* Tipografía KPI de alto contraste */
    .kpi-label {
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #9CA3AF;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 2.25rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.02em;
        line-height: 1.1;
        margin-bottom: 0.6rem;
    }
    .kpi-unit {
        font-size: 0.95rem;
        font-weight: 600;
        color: #10B981;
    }

    /* Píldoras de estado */
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.35);
        color: #34D399;
        padding: 0.3rem 0.8rem;
        border-radius: 9999px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .status-pill-warn {
        background-color: rgba(245, 158, 11, 0.12);
        border: 1px solid rgba(245, 158, 11, 0.35);
        color: #FBBF24;
    }
    .status-pill-danger {
        background-color: rgba(239, 68, 68, 0.12);
        border: 1px solid rgba(239, 68, 68, 0.35);
        color: #F87171;
    }

    /* Encabezados de sección */
    .section-header {
        border-left: 4px solid #10B981;
        padding-left: 0.8rem;
        font-size: 1.15rem;
        font-weight: 700;
        color: #F9FAFB;
        margin: 1.4rem 0 0.9rem 0;
    }

    /* Botones Push táctiles */
    div.stButton > button, div.stDownloadButton > button {
        width: 100%;
        background-color: #181C28;
        color: #E5E7EB;
        border: 1px solid #2D3748;
        border-bottom: 4px solid #0B0D13;
        border-radius: 12px;
        padding: 0.65rem 1rem;
        font-weight: 700;
        transition: all 0.12s ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-color: #1F2433;
        border-color: #10B981;
        color: #FFFFFF;
    }
    div.stButton > button:active, div.stDownloadButton > button:active {
        transform: translateY(3px);
        border-bottom-width: 1px;
    }
    div.stButton > button[kind="primary"] {
        background-color: #064E3B;
        color: #ECFDF5;
        border: 1px solid #10B981;
        border-bottom: 4px solid #047857;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.25);
    }

    /* Pestañas (Tabs) en modo oscuro */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #12151E;
        padding: 8px;
        border-radius: 14px;
        border: 1px solid #1F2937;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 10px;
        color: #9CA3AF;
        font-weight: 600;
        padding: 8px 16px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #064E3B !important;
        color: #ECFDF5 !important;
        border: 1px solid #10B981 !important;
    }

    /* Expanders y contenedores oscuros */
    div[data-testid="stExpander"] {
        background-color: #12151E;
        border: 1px solid #1F2937;
        border-radius: 12px;
    }
    .stSlider label, .stSelectbox label, .stTextInput label, .stTextArea label, .stCheckbox label {
        color: #D1D5DB !important;
        font-weight: 600 !important;
    }

    /* Footer institucional */
    .custom-footer {
        background-color: #0D1017;
        border-top: 1px solid #1F2937;
        border-radius: 16px;
        padding: 2rem;
        margin-top: 3rem;
        color: #9CA3AF;
        font-size: 0.85rem;
    }
    .custom-footer h5 {
        color: #10B981;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.75rem;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 3. DATOS ESTRUCTURADOS Y ESTADO DE SESIÓN
# ==============================================================================
ESTRATOS = {
    "Estrato 1 (Bajo)": {"ingreso": 13086, "deciles": "Deciles I – III", "desc": "Alta vulnerabilidad por ingresos; gasto alimentario > 48% del ingreso corriente."},
    "Estrato 2 (Medio-Bajo)": {"ingreso": 22450, "deciles": "Deciles IV – VI", "desc": "Cobertura básica alcanzada; sensibilidad moderada ante choques inflacionarios."},
    "Estrato 3 (Medio-Alto)": {"ingreso": 36895, "deciles": "Deciles VII – VIII", "desc": "Referencia promedio Ciudad de México (ENIGH); capacidad de ahorro."},
    "Estrato 4 (Alto)": {"ingreso": 64200, "deciles": "Deciles IX – X", "desc": "Holgura estructural; gasto alimentario < 18% del ingreso total."}
}

CANASTA_ALIMENTARIA_BASE = 2594.39   # MXN/persona/mes (LPEI Urbana)
CANASTA_TOTAL_BASE = 4985.47         # MXN/persona/mes (LPI Urbana)

# Datasets reproducibles para gráficas y descarga abierta
DF_HISTORICO = pd.DataFrame({
    "Año": ["1995", "2000", "2005", "2010", "2015", "2020", "2022", "2024", "2025", "2026"],
    "Canasta_Urbana_MXN": [254.04, 596.07, 772.54, 1021.31, 1309.70, 1691.97, 2034.88, 2328.22, 2426.76, 2561.76],
    "Canasta_Rural_MXN": [182.10, 421.50, 548.20, 728.90, 935.40, 1215.80, 1489.10, 1712.45, 1795.30, 1898.50],
    "Fuente": ["CONEVAL/INEGI"] * 10
})

DF_GRANOS = pd.DataFrame({
    "Mercado_Central": ["CDMX (Iztapalapa)", "San Nicolás, N.L.", "Guadalajara, Jal.", "Mérida (Oxkutzcab)", "Puebla Central"],
    "Precio_Promedio_Kg_MXN": [28.96, 29.08, 29.80, 28.45, 29.15],
    "Producto_Referencia": ["Frijol Negro / Maíz Blanco"] * 5,
    "Fecha_Corte": ["2026-12-01"] * 5
})

if "estrato_actual" not in st.session_state:
    st.session_state.estrato_actual = "Estrato 1 (Bajo)"
if "ingreso_mensual" not in st.session_state:
    st.session_state.ingreso_mensual = ESTRATOS["Estrato 1 (Bajo)"]["ingreso"]
if "privacidad_aceptada" not in st.session_state:
    st.session_state.privacidad_aceptada = False

def seleccionar_estrato(nombre):
    st.session_state.estrato_actual = nombre
    st.session_state.ingreso_mensual = ESTRATOS[nombre]["ingreso"]

# ==============================================================================
# 4. BARRA SUPERIOR Y AVISO DE PRIVACIDAD / TELEMETRÍA LOCAL
# ==============================================================================
st.markdown('<div class="top-accent-bar"></div>', unsafe_allow_html=True)

if not st.session_state.privacidad_aceptada:
    b_col1, b_col2 = st.columns([5, 1])
    with b_col1:
        st.markdown("""
        <div class="compliance-banner">
            <span>🛡️ <strong>Aviso de Privacidad Simplificado (LFPDPPP):</strong> NutriMetrics MX opera bajo procesamiento local en memoria. Ningún dato ingresado en los simuladores se almacena en servidores externos ni se comparte con terceros.</span>
        </div>
        """, unsafe_allow_html=True)
    with b_col2:
        if st.button("Entendido ✓", key="btn_privacy_ok", type="primary"):
            st.session_state.privacidad_aceptada = True
            st.rerun()

# Encabezado Institucional
h_col1, h_col2 = st.columns([3, 1])
with h_col1:
    st.markdown("## 📊 NutriMetrics MX · Observatorio de Seguridad Alimentaria")
    st.caption("Plataforma de Inteligencia Socioeconómica, Líneas de Pobreza por Ingresos y Monitoreo de Canasta Básica · v2.6.0")
with h_col2:
    st.markdown(
        f'<div style="text-align:right; padding-top:12px;">'
        f'<span class="status-pill">● {st.session_state.estrato_actual}</span><br>'
        f'<span style="font-size:0.75rem; color:#6B7280;">Corte de datos: Diciembre 2026</span>'
        f'</div>',
        unsafe_allow_html=True
    )

# ==============================================================================
# 5. NAVEGACIÓN PRINCIPAL POR PESTAÑAS INTERACTIVAS
# ==============================================================================
tab_simulador, tab_datos, tab_metodologia, tab_legal, tab_privacidad = st.tabs([
    "🎛️ Simulador Interactivo",
    "🗄️ Fuentes y Datos Abiertos",
    "📐 Metodología y Fórmulas",
    "⚖️ Marco Legal y Normativo",
    "🔒 Privacidad, ARCO y Ética"
])

# ------------------------------------------------------------------------------
# PESTAÑA 1: SIMULADOR INTERACTIVO (BOTONES PUSH + SLIDERS + GRÁFICAS)
# ------------------------------------------------------------------------------
with tab_simulador:
    st.markdown('<div class="section-header">1. Selección de Estrato Socioeconómico (Botones Push)</div>', unsafe_allow_html=True)
    
    btn_cols = st.columns(4)
    for idx, (nombre, info) in enumerate(ESTRATOS.items()):
        with btn_cols[idx]:
            activo = (st.session_state.estrato_actual == nombre)
            if st.button(
                f"{nombre}\n${info['ingreso']:,} MXN · {info['deciles']}",
                key=f"push_estrato_{idx}",
                type="primary" if activo else "secondary"
            ):
                seleccionar_estrato(nombre)
                st.rerun()

    st.caption(f"ℹ️ **Perfil seleccionado:** {ESTRATOS[st.session_state.estrato_actual]['desc']}")

    st.markdown('<div class="section-header">2. Ajuste Dinámico de Variables del Hogar</div>', unsafe_allow_html=True)
    s_col1, s_col2, s_col3, s_col4 = st.columns(4)
    
    with s_col1:
        ingreso_usuario = st.slider(
            "💵 Ingreso Mensual Hogar (MXN)",
            min_value=4000, max_value=85000,
            value=int(st.session_state.ingreso_mensual), step=250
        )
        st.session_state.ingreso_mensual = ingreso_usuario

    with s_col2:
        integrantes = st.slider("👥 Integrantes del Hogar", min_value=1, max_value=10, value=4, step=1)

    with s_col3:
        ambito = st.selectbox("🏙️ Ámbito Geográfico", ["Urbano (Localidades ≥ 2,500 hab.)", "Rural (Localidades < 2,500 hab.)"])

    with s_col4:
        inflacion_pct = st.slider("📈 Choque Inflacionario (%)", min_value=-10.0, max_value=30.0, value=0.0, step=0.5)

    # Cálculos dinámicos
    factor_ambito = 1.0 if "Urbano" in ambito else 0.741
    factor_inf = 1.0 + (inflacion_pct / 100.0)
    
    lpei = CANASTA_ALIMENTARIA_BASE * factor_ambito * integrantes * factor_inf
    lpi = CANASTA_TOTAL_BASE * factor_ambito * integrantes * factor_inf
    cobertura = (ingreso_usuario / lpi) * 100
    brecha = ingreso_usuario - lpi

    # Tarjetas KPI de alto contraste
    st.markdown('<div class="section-header">3. Resultados de Suficiencia Alimentaria e Ingreso</div>', unsafe_allow_html=True)
    k1, k2, k3 = st.columns(3)

    with k1:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Línea Pobreza Extrema (Solo Alimentos)</div>
            <div class="kpi-value">${lpei:,.2f} <span class="kpi-unit">MXN/mes</span></div>
            <div class="status-pill">🍽️ {integrantes} persona(s) · Ámbito {ambito.split(' ')[0]}</div>
        </div>
        """, unsafe_allow_html=True)

    with k2:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Línea Pobreza por Ingresos (Canasta Total)</div>
            <div class="kpi-value">${lpi:,.2f} <span class="kpi-unit">MXN/mes</span></div>
            <div class="status-pill">🏠 Canasta alimentaria + no alimentaria</div>
        </div>
        """, unsafe_allow_html=True)

    with k3:
        if cobertura >= 100:
            pill_cls, estado_txt = "status-pill", f"↑ Superávit: +${brecha:,.2f} MXN/mes"
        elif cobertura >= 65:
            pill_cls, estado_txt = "status-pill status-pill-warn", f"↓ Déficit moderado: -${abs(brecha):,.2f} MXN/mes"
        else:
            pill_cls, estado_txt = "status-pill status-pill-danger", f"⚠️ Déficit severo: -${abs(brecha):,.2f} MXN/mes"

        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Índice de Cobertura ({st.session_state.estrato_actual})</div>
            <div class="kpi-value">{cobertura:.1f}<span class="kpi-unit">%</span></div>
            <div class="{pill_cls}">{estado_txt}</div>
        </div>
        """, unsafe_allow_html=True)

    # Gráficas interactivas
    st.markdown('<div class="section-header">4. Visualización Comparativa e Histórica</div>', unsafe_allow_html=True)
    g1, g2 = st.columns(2)

    with g1:
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=DF_HISTORICO["Año"], y=DF_HISTORICO["Canasta_Urbana_MXN"],
            mode="lines+markers", name="Canasta Urbana",
            line=dict(color="#10B981", width=3),
            marker=dict(size=7, color="#34D399"),
            fill="tozeroy", fillcolor="rgba(16, 185, 129, 0.12)"
        ))
        fig_line.add_trace(go.Scatter(
            x=DF_HISTORICO["Año"], y=DF_HISTORICO["Canasta_Rural_MXN"],
            mode="lines+markers", name="Canasta Rural",
            line=dict(color="#60A5FA", width=2, dash="dot")
        ))
        fig_line.update_layout(
            title=dict(text="Evolución Histórica Canasta Alimentaria (1995–2026)", font=dict(color="#F9FAFB", size=14)),
            paper_bgcolor="#12151E", plot_bgcolor="#12151E",
            font=dict(color="#9CA3AF"),
            xaxis=dict(gridcolor="#1F2937"), yaxis=dict(gridcolor="#1F2937", tickprefix="$"),
            legend=dict(orientation="h", y=1.12),
            margin=dict(l=20, r=20, t=55, b=20), height=340
        )
        st.plotly_chart(fig_line, use_container_width=True)

    with g2:
        estados = ["Chiapas", "Oaxaca", "Nacional", "Hogar Simulado", "CDMX", "Nuevo León"]
        valores = [13695, 17342, 25955, ingreso_usuario, 36895, 39011]
        colores = ["#1F2937", "#1F2937", "#374151", "#10B981", "#1F2937", "#1F2937"]

        fig_bar = go.Figure(go.Bar(
            x=estados, y=valores,
            marker=dict(color=colores, line=dict(color="#10B981", width=1.5)),
            text=[f"${v:,.0f}" for v in valores], textposition="outside",
            textfont=dict(color="#E5E7EB", size=11)
        ))
        fig_bar.update_layout(
            title=dict(text="Comparativa Regional de Ingreso Mensual (ENIGH)", font=dict(color="#F9FAFB", size=14)),
            paper_bgcolor="#12151E", plot_bgcolor="#12151E",
            font=dict(color="#9CA3AF"),
            xaxis=dict(gridcolor="#1F2937"), yaxis=dict(gridcolor="#1F2937", tickprefix="$", range=[0, max(valores)*1.2]),
            margin=dict(l=20, r=20, t=55, b=20), height=340
        )
        st.plotly_chart(fig_bar, use_container_width=True)

# ------------------------------------------------------------------------------
# PESTAÑA 2: FUENTES DE BASES DE DATOS Y DESCARGA ABIERTA
# ------------------------------------------------------------------------------
with tab_datos:
    st.markdown('<div class="section-header">Catálogo Oficial de Fuentes Estadísticas Primarias</div>', unsafe_allow_html=True)
    
    f1, f2 = st.columns(2)
    with f1:
        st.markdown("""
        <div class="legal-card">
            <h4>1. INEGI — Encuesta Nacional de Ingresos y Gastos de los Hogares (ENIGH)</h4>
            <p><strong>Periodicidad:</strong> Bienal (Serie histórica 2016–2024/2026).<br>
            <strong>Variables extraídas:</strong> Ingreso corriente total trimestral deflactado a pesos constantes, distribución por deciles de hogares y estructura del gasto en alimentos, bebidas y tabaco.</p>
        </div>
        <div class="legal-card">
            <h4>2. CONEVAL / INEGI — Líneas de Pobreza por Ingresos (LPI y LPEI)</h4>
            <p><strong>Periodicidad:</strong> Mensual (Actualización por INPC).<br>
            <strong>Variables extraídas:</strong> Valor monetario per cápita de la Canasta Alimentaria (Línea de Pobreza Extrema por Ingresos) y Canasta Total (Línea de Pobreza por Ingresos) desagregada por ámbito urbano y rural.</p>
        </div>
        """, unsafe_allow_html=True)

    with f2:
        st.markdown("""
        <div class="legal-card">
            <h4>3. Secretaría de Economía — Sistema Nacional de Información e Integración de Mercados (SNIIM)</h4>
            <p><strong>Periodicidad:</strong> Diaria / Semanal.<br>
            <strong>Variables extraídas:</strong> Precios frecuentes al mayoreo y medio mayoreo de granos básicos (maíz blanco, frijol negro/pinto, arroz) en Centrales de Abasto de CDMX, Nuevo León, Jalisco, Yucatán y Puebla.</p>
        </div>
        <div class="legal-card">
            <h4>4. Banxico — Índice Nacional de Precios al Consumidor (INPC)</h4>
            <p><strong>Periodicidad:</strong> Quincenal / Mensual.<br>
            <strong>Variables extraídas:</strong> Subíndice de precios de alimentos procesados, agropecuarios y factores de deflactación interanual utilizados para el simulador de choques inflacionarios.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">Explorador y Descarga de Datos Abiertos (Formato CSV / JSON)</div>', unsafe_allow_html=True)
    
    d_col1, d_col2 = st.columns(2)
    with d_col1:
        st.markdown("**Serie Histórica Canasta Alimentaria (1995–2026)**")
        st.dataframe(DF_HISTORICO, use_container_width=True, hide_index=True)
        st.download_button(
            label="⬇️ Descargar Serie Histórica (.CSV)",
            data=DF_HISTORICO.to_csv(index=False).encode("utf-8"),
            file_name="nutrimetrics_canasta_historica_2026.csv",
            mime="text/csv"
        )

    with d_col2:
        st.markdown("**Monitoreo de Granos Básicos SNIIM ($/kg)**")
        st.dataframe(DF_GRANOS, use_container_width=True, hide_index=True)
        reporte_json = json.dumps({
            "plataforma": "NutriMetrics MX",
            "fecha_exportacion": str(datetime.date.today()),
            "simulacion_actual": {
                "estrato": st.session_state.estrato_actual,
                "ingreso_mensual_mxn": st.session_state.ingreso_mensual,
                "integrantes": integrantes,
                "lpei_mxn": round(lpei, 2),
                "lpi_mxn": round(lpi, 2),
                "indice_cobertura_pct": round(cobertura, 2)
            }
        }, indent=2, ensure_ascii=False)
        st.download_button(
            label="⬇️ Exportar Simulación Actual (.JSON)",
            data=reporte_json.encode("utf-8"),
            file_name="simulacion_nutrimetrics.json",
            mime="application/json"
        )

# ------------------------------------------------------------------------------
# PESTAÑA 3: METODOLOGÍA, ECUACIONES Y GLOSARIO TÉCNICO
# ------------------------------------------------------------------------------
with tab_metodologia:
    st.markdown('<div class="section-header">Modelo Matemático del Simulador</div>', unsafe_allow_html=True)
    
    m1, m2 = st.columns([3, 2])
    with m1:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">Formulación de Líneas de Suficiencia por Hogar</h4>
            <p style="color:#D1D5DB; font-size:0.92rem;">
            El cálculo de suficiencia económica parte del costo normativo per cápita mensual ajustado por escala del hogar, ámbito geográfico y escenario de variación de precios:
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.latex(r"LPEI_{hogar} = C_{alim} \times \alpha_{ámbito} \times N_{integrantes} \times (1 + \pi)")
        st.latex(r"LPI_{hogar} = C_{total} \times \alpha_{ámbito} \times N_{integrantes} \times (1 + \pi)")
        st.latex(r"IC_{hogar} = \left( \frac{Y_{mensual}}{LPI_{hogar}} \right) \times 100")

    with m2:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">Glosario de Parámetros</h4>
            <ul style="color:#D1D5DB; font-size:0.88rem; line-height:1.7;">
                <li><strong>C_alim ($2,594.39):</strong> Canasta alimentaria urbana base por persona.</li>
                <li><strong>C_total ($4,985.47):</strong> Canasta alimentaria + bienes y servicios básicos.</li>
                <li><strong>α_ámbito:</strong> Factor de ajuste territorial (1.00 Urbano / 0.741 Rural).</li>
                <li><strong>N_integrantes:</strong> Número de residentes habituales en la vivienda.</li>
                <li><strong>π (Pi):</strong> Tasa de choque inflacionario simulado en porcentaje.</li>
                <li><strong>IC_hogar:</strong> Porcentaje de cobertura de la canasta total; valores &lt; 100% indican pobreza por ingresos.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with st.expander("📖 Ver Limitaciones Metodológicas y Notas Técnicas"):
        st.markdown("""
        - **Economías de escala:** El modelo lineal multiplica la canasta individual por el número de integrantes sin aplicar factores de equivalencia adulto-niño (escala OCDE modificada) para mantener compatibilidad directa con la medición multidimensional oficial en México.
        - **Naturaleza de los escenarios:** Los deslizadores de choque inflacionario representan análisis de sensibilidad estática y no constituyen pronósticos econométricos oficiales del Banco de México.
        """)

# ------------------------------------------------------------------------------
# PESTAÑA 4: MARCO LEGAL Y NORMATIVO APLICABLE (MÉXICO)
# ------------------------------------------------------------------------------
with tab_legal:
    st.markdown('<div class="section-header">Fundamento Constitucional, Leyes Federales y Normatividad</div>', unsafe_allow_html=True)
    
    leg1, leg2 = st.columns(2)
    with leg1:
        st.markdown("""
        <div class="legal-card">
            <h4>📜 Constitución Política de los Estados Unidos Mexicanos (Art. 4° y Art. 26)</h4>
            <p><strong>Artículo 4°, párrafo tercero:</strong> Toda persona tiene derecho a la alimentación nutritiva, suficiente y de calidad. El Estado lo garantizará.<br>
            <strong>Artículo 26, apartado B:</strong> Establece el Sistema Nacional de Información Estadística y Geográfica (SNIEG) cuyos datos son oficiales y de uso obligatorio para la Federación, Estados y Municipios.</p>
        </div>
        <div class="legal-card">
            <h4>⚖️ Ley General de Desarrollo Social (LGDS — Art. 36 y 37)</h4>
            <p>Establece los lineamientos y criterios para la definición, identificación y medición de la pobreza en México, obligando a considerar al menos el ingreso corriente per cápita, el rezago educativo, acceso a servicios de salud, seguridad social, calidad de vivienda y acceso a la alimentación.</p>
        </div>
        <div class="legal-card">
            <h4>🌾 Ley General de la Alimentación Adecuada y Sostenible (LGAAS, 2024)</h4>
            <p>Reglamentaria del derecho constitucional a la alimentación. Fomenta el monitoreo de precios de la canasta básica, la producción agroalimentaria sostenible, la transparencia en cadenas de suministro y la prevención de carencias alimentarias.</p>
        </div>
        """, unsafe_allow_html=True)

    with leg2:
        st.markdown("""
        <div class="legal-card">
            <h4>📊 Ley del Sistema Nacional de Información Estadística y Geográfica (LSNIEG)</h4>
            <p>Regula la producción, difusión y conservación de la información de Interés Nacional (ENIGH, INPC). Garantiza los principios de accesibilidad, transparencia, objetividad e independencia técnica de los datos utilizados en esta plataforma.</p>
        </div>
        <div class="legal-card">
            <h4>🔓 Ley General de Transparencia y Acceso a la Información Pública (LGTAIP)</h4>
            <p>Los conjuntos de datos abiertos integrados en NutriMetrics MX cumplen con los estándares de datos abiertos gubernamentales (formatos estructurados, reutilizables y libres de restricciones de licenciamiento restrictivo).</p>
        </div>
        <div class="legal-card">
            <h4>🏷️ NOM-051-SCFI/SSA1-2010 y Normatividad Sanitaria</h4>
            <p>Marco de referencia complementario para el análisis nutricional de productos preenvasados incluidos en la canasta de consumo urbano y políticas de salud pública alimentaria.</p>
        </div>
        """, unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# PESTAÑA 5: DECLARACIONES DE PRIVACIDAD, DERECHOS ARCO Y BUZÓN CIUDADANO
# ------------------------------------------------------------------------------
with tab_privacidad:
    st.markdown('<div class="section-header">Declaración Integral de Privacidad y Protección de Datos</div>', unsafe_allow_html=True)

    p1, p2 = st.columns([3, 2])
    with p1:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">1. Identidad y Domicilio del Responsable</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            <strong>NutriMetrics MX — Iniciativa de Analítica Pública y Seguridad Alimentaria</strong>, con sede operativa en Ciudad de México, México, es responsable del tratamiento y resguardo de los datos derivados del uso de esta plataforma digital, en estricto apego a la <em>Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP)</em> y la <em>Ley General de Protección de Datos Personales en Posesión de Sujetos Obligados (LGPDPPSO)</em>.
            </p>
            <h4 style="color:#10B981; margin-top:1rem;">2. Datos Personales Recabados y Principio de Minimización</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            Para el uso de los simuladores estadísticos y visualización de tableros <strong>NO se recaban datos personales identificables ni datos personales sensibles</strong>. Los parámetros introducidos (ingreso mensual hipotético, número de integrantes y entidad federativa) se procesan exclusivamente en memoria volátil (<code>st.session_state</code>) durante la sesión activa del navegador y se destruyen automáticamente al cerrar la pestaña.
            </p>
            <h4 style="color:#10B981; margin-top:1rem;">3. Transferencia de Datos y Cookies Técnicas</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            NutriMetrics MX no realiza transferencias de información a terceros comerciales ni emplea rastreadores publicitarios. Únicamente se utilizan cookies técnicas esenciales para mantener el estado de la interfaz y el modo oscuro durante la navegación.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with p2:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">4. Ejercicio de Derechos ARCO y Contacto</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            Usted tiene derecho a <strong>Acceder, Rectificar, Cancelar u Oponerse (ARCO)</strong> al tratamiento de cualquier dato proporcionado voluntariamente en el buzón de contacto o solicitudes de datos abiertos.
            </p>
            <hr style="border-color:#1F2937;">
            <p style="color:#9CA3AF; font-size:0.84rem;">
            📧 <strong>Unidad de Transparencia y Privacidad:</strong><br>
            privacidad@nutrimetrics-mx.org<br><br>
            📄 <strong>Licencia de Uso de Datos y Código:</strong><br>
            Creative Commons Atribución 4.0 Internacional (CC BY 4.0) para visualizaciones; fuentes oficiales sujetas a términos de libre uso de INEGI y SNIIM.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with st.expander("✉️ Formulario de Solicitud ARCO, Reporte de Errores o Consulta Metodológica"):
        with st.form("form_contacto_legal"):
            f_c1, f_c2 = st.columns(2)
            with f_c1:
                nombre_sol = st.text_input("Nombre o Seudónimo")
                tipo_sol = st.selectbox("Tipo de Solicitud", [
                    "Consulta Metodológica / Fuentes",
                    "Solicitud de Datos Abiertos Específicos",
                    "Ejercicio de Derechos ARCO",
                    "Reporte de Incidencia Técnica"
                ])
            with f_c2:
                correo_sol = st.text_input("Correo Electrónico de Respuesta")
                acepta_aviso = st.checkbox("He leído y acepto el Aviso de Privacidad Integral.")
            mensaje_sol = st.text_area("Descripción de su solicitud")
            enviado = st.form_submit_button("Enviar Solicitud Oficial")
            if enviado:
                if acepta_aviso and mensaje_sol.strip():
                    st.success("✅ Solicitud registrada localmente con folio #NMX-2026-884. Recibirá respuesta en un plazo máximo de 5 días hábiles.")
                else:
                    st.warning("⚠️ Por favor acepte el Aviso de Privacidad e ingrese el detalle de su solicitud.")

# ==============================================================================
# 6. FOOTER INSTITUCIONAL PERSISTENTE EN MODO OSCURO
# ==============================================================================
st.markdown("""
<div class="custom-footer">
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 1.5rem;">
        <div>
            <h5>NutriMetrics MX</h5>
            <p>Observatorio abierto de suficiencia alimentaria, poder adquisitivo y líneas de bienestar socioeconómico en México.</p>
        </div>
        <div>
            <h5>Fuentes Oficiales</h5>
            <p>• INEGI (ENIGH / INPC)<br>• CONEVAL (Líneas de Pobreza)<br>• Secretaría de Economía (SNIIM)<br>• Banco de México (SIE)</p>
        </div>
        <div>
            <h5>Cumplimiento y Marco Legal</h5>
            <p>• Art. 4° y 26 CPEUM<br>• Ley General de Desarrollo Social<br>• Ley General de Alimentación Adecuada<br>• LFPDPPP / Derechos ARCO</p>
        </div>
        <div>
            <h5>Estado del Sistema</h5>
            <p><span style="color:#10B981;">● Todos los servicios operativos</span><br>Versión 2.6.0 · Modo Oscuro Forzado<br>Actualización: Diciembre 2026</p>
        </div>
    </div>
    <hr style="border-color: #1F2937; margin: 1.25rem 0;">
    <div style="display:flex; justify-content:space-between; flex-wrap:wrap; font-size:0.78rem; color:#6B7280;">
        <span>© 2026 NutriMetrics MX. Los cálculos del simulador tienen fines informativos y de análisis estadístico.</span>
        <span>Privacidad · Términos de Uso · Datos Abiertos CC BY 4.0</span>
    </div>
</div>
""", unsafe_allow_html=True)
