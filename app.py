import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# 1. CONFIGURACIÓN DE PÁGINA
st.set_page_config(
    page_title="NutriMetrics MX | Simulador Socioeconómico",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. ESTILOS CSS PERSONALIZADOS (MODO OSCURO + ESMERALDA NEÓN + BOTONES PUSH)
st.markdown("""
<style>
    /* Fondo principal y eliminación de blancos */
    .stApp {
        background-color: #090A0F;
        color: #F3F4F6;
        background-image: 
            linear-gradient(rgba(16, 185, 129, 0.03) 1px, transparent 1px),
            linear-gradient(90deg, rgba(16, 185, 129, 0.03) 1px, transparent 1px);
        background-size: 32px 32px;
    }

    /* Barra decorativa superior neón */
    .top-accent-bar {
        height: 4px;
        width: 100%;
        background: linear-gradient(90deg, #059669, #10B981, #34D399, #10B981, #059669);
        border-radius: 99px;
        margin-bottom: 1.5rem;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.5);
    }

    /* Islas interactivas (Tarjetas oscuras con borde sutil) */
    .island-card {
        background-color: #12151E;
        border: 1px solid #1F2937;
        border-radius: 16px;
        padding: 1.4rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.6);
        transition: all 0.25s ease;
        margin-bottom: 1rem;
    }
    .island-card:hover {
        border-color: rgba(16, 185, 129, 0.45);
        box-shadow: 0 10px 30px -5px rgba(16, 185, 129, 0.12);
    }

    /* Tipografía de KPIs (Alto contraste solucionado) */
    .kpi-label {
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #9CA3AF;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 2.35rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.02em;
        line-height: 1.1;
        margin-bottom: 0.6rem;
    }
    .kpi-unit {
        font-size: 1rem;
        font-weight: 600;
        color: #10B981;
    }

    /* Píldora de estado / ingreso medio */
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.35);
        color: #34D399;
        padding: 0.35rem 0.85rem;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .status-pill-warn {
        background-color: rgba(245, 158, 11, 0.12);
        border: 1px solid rgba(245, 158, 11, 0.35);
        color: #FBBF24;
    }

    /* Títulos de sección con acento vertical */
    .section-header {
        border-left: 4px solid #10B981;
        padding-left: 0.75rem;
        font-size: 1.15rem;
        font-weight: 700;
        color: #F9FAFB;
        margin: 1.2rem 0 0.9rem 0;
    }

    /* Estilizado de Botones Push de Streamlit */
    div.stButton > button {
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
    div.stButton > button:hover {
        background-color: #1F2433;
        border-color: #10B981;
        color: #FFFFFF;
    }
    div.stButton > button:active {
        transform: translateY(3px);
        border-bottom-width: 1px;
    }

    /* Botón activo (Primary) en Esmeralda Neón */
    div.stButton > button[kind="primary"] {
        background-color: #064E3B;
        color: #ECFDF5;
        border: 1px solid #10B981;
        border-bottom: 4px solid #047857;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.25);
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #047857;
        color: #FFFFFF;
    }

    /* Ajuste de Sliders y Selectboxes en oscuro */
    .stSlider label, .stSelectbox label {
        color: #D1D5DB !important;
        font-weight: 600 !important;
    }
    div[data-baseweb="select"] > div {
        background-color: #181C28 !important;
        border-color: #2D3748 !important;
        color: #FFFFFF !important;
    }
    
    /* Ocultar menú superior de Streamlit para look de app nativa */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# 3. DATOS BASE Y ESTADO DE SESIÓN
ESTRATOS = {
    "Estrato 1 (Bajo)": {"ingreso": 13086, "desc": "Deciles I–III | Vulnerabilidad alta"},
    "Estrato 2 (Medio-Bajo)": {"ingreso": 22450, "desc": "Deciles IV–VI | Ingreso medio"},
    "Estrato 3 (Medio-Alto)": {"ingreso": 36895, "desc": "Deciles VII–VIII | Referencia CDMX"},
    "Estrato 4 (Alto)": {"ingreso": 64200, "desc": "Deciles IX–X | Holgura alimentaria"}
}

CANASTA_ALIMENTARIA_BASE = 2594.39   # MXN/persona/mes (base $10,377.56 / 4 personas)
CANASTA_TOTAL_BASE = 4985.47         # MXN/persona/mes (base $19,941.88 / 4 personas)

if "estrato_actual" not in st.session_state:
    st.session_state.estrato_actual = "Estrato 1 (Bajo)"
if "ingreso_mensual" not in st.session_state:
    st.session_state.ingreso_mensual = ESTRATOS["Estrato 1 (Bajo)"]["ingreso"]

def seleccionar_estrato(nombre_estrato):
    st.session_state.estrato_actual = nombre_estrato
    st.session_state.ingreso_mensual = ESTRATOS[nombre_estrato]["ingreso"]

# 4. ENCABEZADO Y DECORACIÓN SUPERIOR
st.markdown('<div class="top-accent-bar"></div>', unsafe_allow_html=True)

col_head1, col_head2 = st.columns([3, 1])
with col_head1:
    st.markdown("### 📊 NutriMetrics MX · Monitor de Seguridad Alimentaria")
    st.caption("Simulador interactivo de Líneas de Pobreza, Canasta Básica e Índice de Cobertura por Hogar")
with col_head2:
    st.markdown(
        f'<div style="text-align:right; padding-top:8px;">'
        f'<span class="status-pill">● Activo: {st.session_state.estrato_actual}</span>'
        f'</div>',
        unsafe_allow_html=True
    )

# 5. ISLA 1: BOTONES PUSH DE ESTRATO + SLIDERS INTERACTIVOS
st.markdown('<div class="section-header">Selección Rápida de Estrato y Parámetros del Hogar</div>', unsafe_allow_html=True)

btn_cols = st.columns(4)
for idx, (nombre, info) in enumerate(ESTRATOS.items()):
    with btn_cols[idx]:
        es_activo = (st.session_state.estrato_actual == nombre)
        if st.button(
            f"{nombre}\n(${info['ingreso']:,}/mes)",
            key=f"btn_{idx}",
            type="primary" if es_activo else "secondary"
        ):
            seleccionar_estrato(nombre)
            st.rerun()

# Contenedor de Sliders en Isla Oscura
with st.container():
    c_sl1, c_sl2, c_sl3 = st.columns(3)
    with c_sl1:
        ingreso_usuario = st.slider(
            "💵 Ingreso Mensual del Hogar (MXN)",
            min_value=5000,
            max_value=80000,
            value=int(st.session_state.ingreso_mensual),
            step=250
        )
        st.session_state.ingreso_mensual = ingreso_usuario

    with c_sl2:
        integrantes = st.slider(
            "👥 Integrantes del Hogar",
            min_value=1,
            max_value=8,
            value=4,
            step=1
        )

    with c_sl3:
        inflacion_pct = st.slider(
            "📈 Escenario Variación Canasta (%)",
            min_value=-10.0,
            max_value=25.0,
            value=0.0,
            step=0.5
        )

# 6. CÁLCULOS EN TIEMPO REAL
factor_inflacion = 1 + (inflacion_pct / 100.0)
linea_pobreza_extrema = CANASTA_ALIMENTARIA_BASE * integrantes * factor_inflacion
linea_pobreza_ingresos = CANASTA_TOTAL_BASE * integrantes * factor_inflacion
indice_cobertura = (ingreso_usuario / linea_pobreza_ingresos) * 100
brecha_mensual = ingreso_usuario - linea_pobreza_ingresos

# 7. ISLA 2: TARJETAS KPI DE ALTO CONTRASTE (CORRECCIÓN DE TU CAPTURA)
st.markdown('<div class="section-header">Indicadores de Suficiencia e Ingreso</div>', unsafe_allow_html=True)

kpi1, kpi2, kpi3 = st.columns(3)

with kpi1:
    st.markdown(f"""
    <div class="island-card">
        <div class="kpi-label">Línea Pobreza Extrema (Solo Alimentos)</div>
        <div class="kpi-value">${linea_pobreza_extrema:,.2f} <span class="kpi-unit">MXN/mes</span></div>
        <div class="status-pill">🍽️ {integrantes} integrante(s) · Canasta alimentaria</div>
    </div>
    """, unsafe_allow_html=True)

with kpi2:
    st.markdown(f"""
    <div class="island-card">
        <div class="kpi-label">Línea Pobreza por Ingresos (Canasta Total)</div>
        <div class="kpi-value">${linea_pobreza_ingresos:,.2f} <span class="kpi-unit">MXN/mes</span></div>
        <div class="status-pill">🏠 Alimentos + bienes y servicios básicos</div>
    </div>
    """, unsafe_allow_html=True)

with kpi3:
    clase_pill = "status-pill" if indice_cobertura >= 100 else "status-pill status-pill-warn"
    icono_brecha = "↑ Superávit" if brecha_mensual >= 0 else "↓ Déficit"
    st.markdown(f"""
    <div class="island-card">
        <div class="kpi-label">Índice de Cobertura ({st.session_state.estrato_actual.split(' ')[0]} {st.session_state.estrato_actual.split(' ')[1]})</div>
        <div class="kpi-value">{indice_cobertura:.1f}<span class="kpi-unit">%</span></div>
        <div class="{clase_pill}">{icono_brecha}: ${abs(brecha_mensual):,.2f} MXN/mes</div>
    </div>
    """, unsafe_allow_html=True)

# 8. ISLA 3: VISUALIZACIONES INTERACTIVAS EN MODO OSCURO
st.markdown('<div class="section-header">Análisis Histórico y Comparativa Regional</div>', unsafe_allow_html=True)

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    años = ["1995", "2000", "2005", "2010", "2015", "2020", "2022", "2024", "2025", "2026"]
    valores_canasta = [254.04, 596.07, 772.54, 1021.31, 1309.70, 1691.97, 2034.88, 2328.22, 2426.76, 2561.76]

    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(
        x=años,
        y=valores_canasta,
        mode="lines+markers",
        name="Canasta Urbana",
        line=dict(color="#10B981", width=3),
        marker=dict(size=8, color="#34D399", line=dict(width=2, color="#090A0F")),
        fill="tozeroy",
        fillcolor="rgba(16, 185, 129, 0.12)"
    ))
    fig_line.update_layout(
        title=dict(text="Canasta Alimentaria Urbana (MXN/persona)", font=dict(color="#F9FAFB", size=15)),
        paper_bgcolor="#12151E",
        plot_bgcolor="#12151E",
        font=dict(color="#9CA3AF"),
        xaxis=dict(gridcolor="#1F2937", showline=False),
        yaxis=dict(gridcolor="#1F2937", tickprefix="$"),
        margin=dict(l=20, r=20, t=50, b=20),
        height=340
    )
    st.plotly_chart(fig_line, use_container_width=True)

with chart_col2:
    estados = ["Chiapas", "Oaxaca", "Nacional", "Tu Simulación", "CDMX", "Nuevo León"]
    ingresos_reg = [13695, 17342, 25955, ingreso_usuario, 36895, 39011]
    colores_barras = ["#1F2937", "#1F2937", "#374151", "#10B981", "#1F2937", "#1F2937"]

    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(
        x=estados,
        y=ingresos_reg,
        marker=dict(color=colores_barras, line=dict(color="#10B981", width=1.5)),
        text=[f"${v:,.0f}" for v in ingresos_reg],
        textposition="outside",
        textfont=dict(color="#E5E7EB", size=11)
    ))
    fig_bar.update_layout(
        title=dict(text="Ingreso Mensual vs. Referencia ENIGH (MXN)", font=dict(color="#F9FAFB", size=15)),
        paper_bgcolor="#12151E",
        plot_bgcolor="#12151E",
        font=dict(color="#9CA3AF"),
        xaxis=dict(gridcolor="#1F2937"),
        yaxis=dict(gridcolor="#1F2937", tickprefix="$", range=[0, max(ingresos_reg) * 1.18]),
        margin=dict(l=20, r=20, t=50, b=20),
        height=340
    )
    st.plotly_chart(fig_bar, use_container_width=True)
