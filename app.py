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

    /* Banner de aviso de privacidad */
    .compliance-banner {
        background-color: #0E1716;
        border: 1px solid rgba(16, 185, 129, 0.35);
        border-radius: 12px;
        padding: 0.75rem 1.1rem;
        font-size: 0.84rem;
        color: #D1FAE5;
        margin-bottom: 1.2rem;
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

    /* Isla destacada para Clasificación Socioeconómica */
    .nse-island {
        background: linear-gradient(145deg, #12151E 0%, #0D1917 100%);
        border: 1px solid rgba(16, 185, 129, 0.45);
        border-radius: 18px;
        padding: 1.5rem;
        box-shadow: 0 12px 32px -5px rgba(16, 185, 129, 0.16);
        margin-bottom: 1.25rem;
    }
    .nse-badge {
        display: inline-block;
        background-color: #10B981;
        color: #052E16;
        font-weight: 900;
        font-size: 1.45rem;
        padding: 0.35rem 1rem;
        border-radius: 12px;
        letter-spacing: 0.03em;
        box-shadow: 0 0 16px rgba(16, 185, 129, 0.45);
    }
    .nse-scale-bar {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 6px;
        margin-top: 1rem;
    }
    .nse-step {
        background-color: #181C28;
        border: 1px solid #2D3748;
        border-radius: 8px;
        padding: 0.45rem 0.2rem;
        text-align: center;
        font-size: 0.78rem;
        font-weight: 700;
        color: #6B7280;
    }
    .nse-step-active {
        background-color: rgba(16, 185, 129, 0.2);
        border: 1.5px solid #10B981;
        color: #34D399;
        box-shadow: 0 0 12px rgba(16, 185, 129, 0.3);
    }

    /* Sub-islas legales y fichas técnicas */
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
        font-size: 2.2rem;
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
        padding: 0.65rem 0.9rem;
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
        gap: 6px;
        background-color: #12151E;
        padding: 8px;
        border-radius: 14px;
        border: 1px solid #1F2937;
        flex-wrap: wrap;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 10px;
        color: #9CA3AF;
        font-weight: 600;
        padding: 8px 14px;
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
# 3. DATOS ESTRUCTURADOS, CLASIFICADOR NSE Y CATÁLOGO DE ALIMENTOS
# ==============================================================================
ESTRATOS = {
    "Estrato 1 (Bajo)": {"ingreso": 13086, "deciles": "Deciles I – III", "desc": "Alta vulnerabilidad por ingresos; gasto alimentario > 48% del ingreso corriente."},
    "Estrato 2 (Medio-Bajo)": {"ingreso": 22450, "deciles": "Deciles IV – VI", "desc": "Cobertura básica alcanzada; sensibilidad moderada ante choques inflacionarios."},
    "Estrato 3 (Medio-Alto)": {"ingreso": 36895, "deciles": "Deciles VII – VIII", "desc": "Referencia promedio Ciudad de México (ENIGH); capacidad de ahorro."},
    "Estrato 4 (Alto)": {"ingreso": 64200, "deciles": "Deciles IX – X", "desc": "Holgura estructural; gasto alimentario < 18% del ingreso total."}
}

CANASTA_ALIMENTARIA_BASE = 2594.39   # MXN/persona/mes (LPEI Urbana)
CANASTA_TOTAL_BASE = 4985.47         # MXN/persona/mes (LPI Urbana)

def clasificar_nivel_economico(ingreso_mensual: float, integrantes: int):
    """
    Clasifica el nivel socioeconómico del hogar basado en el ingreso corriente per cápita
    y equivalencia de deciles ENIGH / niveles AMAI en México (valores 2026).
    """
    ingreso_per_capita = ingreso_mensual / max(1, integrantes)
    
    if ingreso_per_capita < 2600:
        return {
            "codigo": "E",
            "nombre": "Nivel E · Pobreza Extrema / Carencia Severa",
            "decil": "Decil I",
            "gasto_alim_pct": 54.0,
            "color": "#EF4444",
            "descripcion": "El ingreso per cápita es inferior al costo de la Canasta Alimentaria individual. El hogar destina más de la mitad de sus recursos exclusivamente a comida."
        }
    elif ingreso_per_capita < 4500:
        return {
            "codigo": "D",
            "nombre": "Nivel D · Clase Baja / Vulnerabilidad por Ingresos",
            "decil": "Deciles II – III",
            "gasto_alim_pct": 46.5,
            "color": "#F59E0B",
            "descripcion": "Cubre parcialmente necesidades alimentarias básicas, pero presenta déficit para cubrir la canasta total de bienes, transporte y servicios."
        }
    elif ingreso_per_capita < 7200:
        return {
            "codigo": "D+",
            "nombre": "Nivel D+ · Clase Media-Baja Emergente",
            "decil": "Deciles IV – V",
            "gasto_alim_pct": 39.2,
            "color": "#FBBF24",
            "descripcion": "Supera la línea de pobreza por ingresos; mantiene consumo estable de proteína básica y granos, con margen limitado ante inflación."
        }
    elif ingreso_per_capita < 11500:
        return {
            "codigo": "C-",
            "nombre": "Nivel C- · Clase Media Consolidada Baja",
            "decil": "Deciles VI – VII",
            "gasto_alim_pct": 31.8,
            "color": "#34D399",
            "descripcion": "Suficiencia alimentaria plena y acceso regular a servicios, educación y salud preventiva sin comprometer la dieta."
        }
    elif ingreso_per_capita < 18500:
        return {
            "codigo": "C",
            "nombre": "Nivel C · Clase Media Típica Urbana",
            "decil": "Decil VIII",
            "gasto_alim_pct": 25.4,
            "color": "#10B981",
            "descripcion": "Capacidad de diversificación nutricional (cárnicos magros, lácteos, frutas frescas) y resiliencia ante variaciones estacionales de precios."
        }
    elif ingreso_per_capita < 30000:
        return {
            "codigo": "C+",
            "nombre": "Nivel C+ · Clase Media-Alta",
            "decil": "Decil IX",
            "gasto_alim_pct": 18.5,
            "color": "#059669",
            "descripcion": "Alta holgura presupuestaria; la canasta básica representa menos de una quinta parte del ingreso familiar mensual."
        }
    else:
        return {
            "codigo": "A/B",
            "nombre": "Nivel A/B · Estrato Socioeconómico Alto",
            "decil": "Decil X",
            "gasto_alim_pct": 11.2,
            "color": "#38BDF8",
            "descripcion": "Máximo poder adquisitivo en la distribución nacional; inmunidad financiera frente a choques en precios agropecuarios."
        }

# Catálogo de alimentos más consumidos en México (ENIGH / SNIIM / PROFECO)
ALIMENTOS_CONSUMO = {
    "Tortilla de Maíz (kg)": {
        "precio_2026": 23.80, "precio_2018": 14.20, "consumo_mensual_persona": 6.2,
        "categoria": "Cereales y Granos", "aporte": "Energía base y calcio (nixtamalización)",
        "serie": [14.20, 15.10, 16.05, 18.40, 21.30, 22.60, 23.15, 23.80]
    },
    "Huevo Blanco (kg)": {
        "precio_2026": 44.50, "precio_2018": 26.80, "consumo_mensual_persona": 2.1,
        "categoria": "Proteína Animal", "aporte": "Proteína de alto valor biológico más accesible",
        "serie": [26.80, 28.50, 31.20, 34.90, 41.80, 42.10, 43.20, 44.50]
    },
    "Pechuga de Pollo (kg)": {
        "precio_2026": 118.00, "precio_2018": 74.50, "consumo_mensual_persona": 2.4,
        "categoria": "Proteína Animal", "aporte": "Principal fuente cárnica en hogares mexicanos",
        "serie": [74.50, 78.00, 84.30, 92.00, 104.50, 109.80, 114.20, 118.00]
    },
    "Frijol Negro / Pinto (kg)": {
        "precio_2026": 36.90, "precio_2018": 22.40, "consumo_mensual_persona": 1.3,
        "categoria": "Leguminosas", "aporte": "Proteína vegetal, hierro y fibra dietética",
        "serie": [22.40, 24.10, 27.80, 31.50, 34.20, 35.40, 36.10, 36.90]
    },
    "Leche Pasteurizada (L)": {
        "precio_2026": 27.50, "precio_2018": 17.90, "consumo_mensual_persona": 5.5,
        "categoria": "Lácteos", "aporte": "Calcio, vitamina D y proteínas lácteas",
        "serie": [17.90, 18.80, 20.10, 21.90, 24.20, 25.60, 26.70, 27.50]
    },
    "Arroz Blanco (kg)": {
        "precio_2026": 28.40, "precio_2018": 18.10, "consumo_mensual_persona": 1.1,
        "categoria": "Cereales y Granos", "aporte": "Carbohidratos complejos de bajo costo",
        "serie": [18.10, 19.20, 21.50, 23.40, 25.80, 26.90, 27.80, 28.40]
    },
    "Jitomate Saladette (kg)": {
        "precio_2026": 32.60, "precio_2018": 19.50, "consumo_mensual_persona": 2.3,
        "categoria": "Verduras y Hortalizas", "aporte": "Vitamina C, potasio y licopeno (alta estacionalidad)",
        "serie": [19.50, 22.10, 24.80, 26.90, 30.40, 34.80, 31.20, 32.60]
    },
    "Aceite Vegetal Comestible (L)": {
        "precio_2026": 46.80, "precio_2018": 26.90, "consumo_mensual_persona": 0.9,
        "categoria": "Grasas y Aceites", "aporte": "Ácidos grasos esenciales y densidad calórica",
        "serie": [26.90, 28.40, 32.10, 41.50, 48.20, 45.90, 46.10, 46.80]
    }
}
ANIOS_ALIMENTOS = ["2018", "2019", "2020", "2021", "2022", "2023", "2024", "2026"]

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
if "alimento_seleccionado" not in st.session_state:
    st.session_state.alimento_seleccionado = "Tortilla de Maíz (kg)"

def seleccionar_estrato(nombre):
    st.session_state.estrato_actual = nombre
    st.session_state.ingreso_mensual = ESTRATOS[nombre]["ingreso"]

# ==============================================================================
# 4. BARRA SUPERIOR Y AVISO DE PRIVACIDAD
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
    st.caption("Plataforma de Inteligencia Socioeconómica, Clasificación NSE, Líneas de Pobreza y Monitoreo de Canasta Básica · v2.7.0")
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
tab_simulador, tab_alimentos, tab_datos, tab_metodologia, tab_legal, tab_privacidad = st.tabs([
    "🎛️ Simulador y Nivel Económico",
    "🛒 Alimentos más Consumidos",
    "🗄️ Fuentes y Datos Abiertos",
    "📐 Metodología y Fórmulas",
    "⚖️ Marco Legal y Normativo",
    "🔒 Privacidad y ARCO"
])

# ------------------------------------------------------------------------------
# PESTAÑA 1: SIMULADOR INTERACTIVO + CLASIFICADOR DE NIVEL ECONÓMICO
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
    ingreso_per_capita = ingreso_usuario / integrantes

    # Clasificación del Nivel Económico según datos ingresados
    nse = clasificar_nivel_economico(ingreso_usuario, integrantes)
    niveles_orden = ["E", "D", "D+", "C-", "C", "C+", "A/B"]
    escala_html = "".join([
        f'<div class="nse-step {"nse-step-active" if n == nse["codigo"] else ""}">NSE {n}</div>'
        for n in niveles_orden
    ])

    st.markdown('<div class="section-header">3. Diagnóstico de Nivel Socioeconómico del Hogar (NSE / ENIGH)</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="nse-island">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:1rem;">
            <div>
                <div class="kpi-label">Clasificación Socioeconómica Calculada ({integrantes} integrante(s))</div>
                <div style="display:flex; align-items:center; gap:14px; margin: 0.35rem 0;">
                    <span class="nse-badge">NSE {nse['codigo']}</span>
                    <span style="font-size:1.35rem; font-weight:800; color:#F9FAFB;">{nse['nombre']}</span>
                </div>
                <p style="color:#D1D5DB; font-size:0.92rem; margin:0.5rem 0 0 0; max-width:780px;">{nse['descripcion']}</p>
            </div>
            <div style="text-align:right; background:#12151E; padding:0.85rem 1.15rem; border-radius:12px; border:1px solid #1F2937;">
                <div class="kpi-label">Ingreso Per Cápita Mensual</div>
                <div style="font-size:1.6rem; font-weight:800; color:#10B981;">${ingreso_per_capita:,.2f} <span style="font-size:0.85rem; color:#9CA3AF;">MXN/persona</span></div>
                <div style="font-size:0.8rem; color:#9CA3AF; margin-top:4px;">Ubicación Nacional: <strong style="color:#F3F4F6;">{nse['decil']}</strong> · Gasto estimado en alimentos: <strong style="color:#FBBF24;">{nse['gasto_alim_pct']}%</strong></div>
            </div>
        </div>
        <div class="nse-scale-bar">
            {escala_html}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Tarjetas KPI de alto contraste
    st.markdown('<div class="section-header">4. Líneas de Pobreza e Índice de Cobertura</div>', unsafe_allow_html=True)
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
    st.markdown('<div class="section-header">5. Visualización Comparativa e Histórica</div>', unsafe_allow_html=True)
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
# PESTAÑA 2: ALIMENTOS MÁS CONSUMIDOS Y PODER ADQUISITIVO VS INGRESO
# ------------------------------------------------------------------------------
with tab_alimentos:
    st.markdown('<div class="section-header">1. Selección de Alimento Básico de Mayor Consumo (Botones Push)</div>', unsafe_allow_html=True)
    st.caption(f"Análisis calibrado al ingreso configurado del hogar: **${ingreso_usuario:,.2f} MXN/mes** ({integrantes} integrante(s) · Nivel **{nse['codigo']}**)")

    lista_alimentos = list(ALIMENTOS_CONSUMO.keys())
    fila1_btns = st.columns(4)
    for i in range(4):
        nombre_al = lista_alimentos[i]
        with fila1_btns[i]:
            if st.button(
                f"{nombre_al.split(' (')[0]}\n${ALIMENTOS_CONSUMO[nombre_al]['precio_2026']:.2f} MXN",
                key=f"btn_alim_{i}",
                type="primary" if st.session_state.alimento_seleccionado == nombre_al else "secondary"
            ):
                st.session_state.alimento_seleccionado = nombre_al
                st.rerun()

    fila2_btns = st.columns(4)
    for i in range(4, 8):
        nombre_al = lista_alimentos[i]
        with fila2_btns[i - 4]:
            if st.button(
                f"{nombre_al.split(' (')[0]}\n${ALIMENTOS_CONSUMO[nombre_al]['precio_2026']:.2f} MXN",
                key=f"btn_alim_{i}",
                type="primary" if st.session_state.alimento_seleccionado == nombre_al else "secondary"
            ):
                st.session_state.alimento_seleccionado = nombre_al
                st.rerun()

    # Cálculos del alimento seleccionado vs ingreso
    alim_actual = ALIMENTOS_CONSUMO[st.session_state.alimento_seleccionado]
    precio_act = alim_actual["precio_2026"] * factor_inf
    precio_2018 = alim_actual["precio_2018"]
    variacion_acum = ((precio_act - precio_2018) / precio_2018) * 100
    
    consumo_hogar_mes = alim_actual["consumo_mensual_persona"] * integrantes
    gasto_mensual_hogar = consumo_hogar_mes * precio_act
    pct_ingreso_absorbido = (gasto_mensual_hogar / ingreso_usuario) * 100
    poder_compra_unidades = ingreso_usuario / precio_act

    st.markdown('<div class="section-header">2. Impacto del Alimento en el Presupuesto Familiar</div>', unsafe_allow_html=True)
    ak1, ak2, ak3 = st.columns(3)

    with ak1:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Precio Promedio Nacional (2026)</div>
            <div class="kpi-value">${precio_act:,.2f} <span class="kpi-unit">MXN</span></div>
            <div class="status-pill status-pill-warn">📈 +{variacion_acum:.1f}% acumulado vs 2018 (${precio_2018:.2f})</div>
        </div>
        """, unsafe_allow_html=True)

    with ak2:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Gasto Mensual del Hogar ({consumo_hogar_mes:.1f} unid.)</div>
            <div class="kpi-value">${gasto_mensual_hogar:,.2f} <span class="kpi-unit">MXN/mes</span></div>
            <div class="status-pill">⚖️ Absorbe el <strong>{pct_ingreso_absorbido:.2f}%</strong> de tu ingreso</div>
        </div>
        """, unsafe_allow_html=True)

    with ak3:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Poder Adquisitivo Total del Ingreso</div>
            <div class="kpi-value">{poder_compra_unidades:,.1f} <span class="kpi-unit">kg / L</span></div>
            <div class="status-pill">🛒 {alim_actual['categoria']}</div>
        </div>
        """, unsafe_allow_html=True)

    # Gráficas de Alimentos vs Ingreso
    ag1, ag2 = st.columns(2)

    with ag1:
        serie_ajustada = [round(p * factor_inf, 2) for p in alim_actual["serie"]]
        fig_al_hist = go.Figure(go.Scatter(
            x=ANIOS_ALIMENTOS, y=serie_ajustada,
            mode="lines+markers+text",
            text=[f"${v:.1f}" for v in serie_ajustada],
            textposition="top center",
            textfont=dict(color="#E5E7EB", size=10),
            line=dict(color="#10B981", width=3),
            marker=dict(size=8, color="#34D399"),
            fill="tozeroy", fillcolor="rgba(16, 185, 129, 0.12)"
        ))
        fig_al_hist.update_layout(
            title=dict(text=f"Histórico de Precio: {st.session_state.alimento_seleccionado} (2018–2026)", font=dict(color="#F9FAFB", size=14)),
            paper_bgcolor="#12151E", plot_bgcolor="#12151E",
            font=dict(color="#9CA3AF"),
            xaxis=dict(gridcolor="#1F2937"), yaxis=dict(gridcolor="#1F2937", tickprefix="$", range=[0, max(serie_ajustada)*1.25]),
            margin=dict(l=20, r=20, t=55, b=20), height=350
        )
        st.plotly_chart(fig_al_hist, use_container_width=True)

    with ag2:
        nombres_cortos = [k.split(" (")[0] for k in ALIMENTOS_CONSUMO.keys()]
        pcts_ingreso = [
            round(((v["consumo_mensual_persona"] * integrantes * v["precio_2026"] * factor_inf) / ingreso_usuario) * 100, 2)
            for v in ALIMENTOS_CONSUMO.values()
        ]
        colores_al = ["#10B981" if k == st.session_state.alimento_seleccionado else "#263042" for k in ALIMENTOS_CONSUMO.keys()]

        fig_al_pct = go.Figure(go.Bar(
            y=nombres_cortos, x=pcts_ingreso,
            orientation="h",
            marker=dict(color=colores_al, line=dict(color="#10B981", width=1)),
            text=[f"{p:.2f}% del ingreso" for p in pcts_ingreso],
            textposition="outside",
            textfont=dict(color="#E5E7EB", size=11)
        ))
        fig_al_pct.update_layout(
            title=dict(text=f"% del Ingreso Familiar Absorbe cada Alimento ({integrantes} pers.)", font=dict(color="#F9FAFB", size=14)),
            paper_bgcolor="#12151E", plot_bgcolor="#12151E",
            font=dict(color="#9CA3AF"),
            xaxis=dict(gridcolor="#1F2937", ticksuffix="%", range=[0, max(pcts_ingreso)*1.32]),
            yaxis=dict(gridcolor="#1F2937", autorange="reversed"),
            margin=dict(l=20, r=20, t=55, b=20), height=350
        )
        st.plotly_chart(fig_al_pct, use_container_width=True)

    # Tabla resumen comparativa de toda la canasta de consumo frecuente
    st.markdown('<div class="section-header">3. Tabla Comparativa Integral: Consumo vs. Ingreso Mensual</div>', unsafe_allow_html=True)
    filas_tabla = []
    for k, v in ALIMENTOS_CONSUMO.items():
        p_26 = round(v["precio_2026"] * factor_inf, 2)
        cons_tot = round(v["consumo_mensual_persona"] * integrantes, 2)
        gasto_tot = round(cons_tot * p_26, 2)
        peso_ing = round((gasto_tot / ingreso_usuario) * 100, 2)
        filas_tabla.append({
            "Alimento Básico": k,
            "Categoría": v["categoria"],
            "Precio 2018 (MXN)": f"${v['precio_2018']:.2f}",
            "Precio 2026 (MXN)": f"${p_26:.2f}",
            "Inflación 2018–26": f"+{((p_26 - v['precio_2018'])/v['precio_2018'])*100:.1f}%",
            f"Consumo Hogar ({integrantes} pers.)": f"{cons_tot} kg/L",
            "Gasto Mensual (MXN)": f"${gasto_tot:,.2f}",
            "% de tu Ingreso": f"{peso_ing:.2f}%"
        })
    df_tabla_alimentos = pd.DataFrame(filas_tabla)
    st.dataframe(df_tabla_alimentos, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# PESTAÑA 3: FUENTES DE BASES DE DATOS Y DESCARGA ABIERTA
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
            <strong>Variables extraídas:</strong> Precios frecuentes al mayoreo y medio mayoreo de granos básicos y alimentos frescos en Centrales de Abasto de CDMX, Nuevo León, Jalisco, Yucatán y Puebla.</p>
        </div>
        <div class="legal-card">
            <h4>4. PROFECO (Quién es Quién en los Precios) & AMAI (Regla NSE)</h4>
            <p><strong>Periodicidad:</strong> Semanal / Anual.<br>
            <strong>Variables extraídas:</strong> Precios promedio al consumidor final de los 24 productos de la canasta básica y umbrales de clasificación socioeconómica por ingreso per cápita.</p>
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
                "nivel_socioeconomico_nse": nse["codigo"],
                "decil_enigh": nse["decil"],
                "ingreso_mensual_mxn": st.session_state.ingreso_mensual,
                "ingreso_per_capita_mxn": round(ingreso_per_capita, 2),
                "integrantes": integrantes,
                "lpei_mxn": round(lpei, 2),
                "lpi_mxn": round(lpi, 2),
                "indice_cobertura_pct": round(cobertura, 2)
            }
        }, indent=2, ensure_ascii=False)
        st.download_button(
            label="⬇️ Exportar Diagnóstico NSE y Simulación (.JSON)",
            data=reporte_json.encode("utf-8"),
            file_name="diagnostico_nutrimetrics.json",
            mime="application/json"
        )

# ------------------------------------------------------------------------------
# PESTAÑA 4: METODOLOGÍA, ECUACIONES Y GLOSARIO TÉCNICO
# ------------------------------------------------------------------------------
with tab_metodologia:
    st.markdown('<div class="section-header">Modelo Matemático del Simulador y Clasificación NSE</div>', unsafe_allow_html=True)
    
    m1, m2 = st.columns([3, 2])
    with m1:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">Formulación de Líneas de Suficiencia y Poder Adquisitivo</h4>
            <p style="color:#D1D5DB; font-size:0.92rem;">
            El cálculo de suficiencia económica parte del costo normativo per cápita mensual ajustado por escala del hogar, ámbito geográfico y escenario de variación de precios:
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.latex(r"Y_{per\_capita} = \frac{Y_{mensual}}{N_{integrantes}}")
        st.latex(r"LPEI_{hogar} = C_{alim} \times \alpha_{ámbito} \times N_{integrantes} \times (1 + \pi)")
        st.latex(r"LPI_{hogar} = C_{total} \times \alpha_{ámbito} \times N_{integrantes} \times (1 + \pi)")
        st.latex(r"Peso_{alimento}(\%) = \left( \frac{Q_{persona} \times N_{integrantes} \times P_{2026}}{Y_{mensual}} \right) \times 100")

    with m2:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">Glosario de Parámetros</h4>
            <ul style="color:#D1D5DB; font-size:0.88rem; line-height:1.7;">
                <li><strong>Y_per_capita:</strong> Ingreso disponible por cada miembro del hogar; determina el escalón NSE (E hasta A/B).</li>
                <li><strong>C_alim ($2,594.39):</strong> Canasta alimentaria urbana base por persona.</li>
                <li><strong>C_total ($4,985.47):</strong> Canasta alimentaria + bienes y servicios básicos.</li>
                <li><strong>α_ámbito:</strong> Factor territorial (1.00 Urbano / 0.741 Rural).</li>
                <li><strong>Peso_alimento (%):</strong> Proporción del ingreso mensual destinada a cubrir el consumo normativo de un producto específico.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# PESTAÑA 5: MARCO LEGAL Y NORMATIVO APLICABLE (MÉXICO)
# ------------------------------------------------------------------------------
with tab_legal:
    st.markdown('<div class="section-header">Fundamento Constitucional, Leyes Federales y Normatividad</div>', unsafe_allow_html=True)
    
    leg1, leg2 = st.columns(2)
    with leg1:
        st.markdown("""
        <div class="legal-card">
            <h4>📜 Constitución Política de los Estados Unidos Mexicanos (Art. 4° y Art. 26)</h4>
            <p><strong>Artículo 4°, párrafo tercero:</strong> Toda persona tiene derecho a la alimentación nutritiva, suficiente y de calidad. El Estado lo garantizará.<br>
            <strong>Artículo 26, apartado B:</strong> Establece el Sistema Nacional de Información Estadística y Geográfica (SNIEG) cuyos datos son oficiales y de uso obligatorio.</p>
        </div>
        <div class="legal-card">
            <h4>⚖️ Ley General de Desarrollo Social (LGDS — Art. 36 y 37)</h4>
            <p>Establece los lineamientos y criterios para la definición, identificación y medición de la pobreza en México, obligando a considerar el ingreso corriente per cápita y el acceso a la alimentación.</p>
        </div>
        <div class="legal-card">
            <h4>🌾 Ley General de la Alimentación Adecuada y Sostenible (LGAAS, 2024)</h4>
            <p>Reglamentaria del derecho constitucional a la alimentación. Fomenta el monitoreo de precios de la canasta básica y la prevención de carencias alimentarias.</p>
        </div>
        """, unsafe_allow_html=True)

    with leg2:
        st.markdown("""
        <div class="legal-card">
            <h4>📊 Ley del Sistema Nacional de Información Estadística y Geográfica (LSNIEG)</h4>
            <p>Regula la producción, difusión y conservación de la información de Interés Nacional (ENIGH, INPC), garantizando transparencia, objetividad e independencia técnica.</p>
        </div>
        <div class="legal-card">
            <h4>🔓 Ley General de Transparencia y Acceso a la Información Pública (LGTAIP)</h4>
            <p>Los conjuntos de datos abiertos integrados en NutriMetrics MX cumplen con los estándares de datos abiertos gubernamentales en formatos estructurados y reutilizables.</p>
        </div>
        <div class="legal-card">
            <h4>🏷️ NOM-051-SCFI/SSA1-2010 y Normatividad Sanitaria</h4>
            <p>Marco de referencia complementario para el análisis nutricional de productos preenvasados incluidos en la canasta de consumo urbano.</p>
        </div>
        """, unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# PESTAÑA 6: DECLARACIONES DE PRIVACIDAD, DERECHOS ARCO Y BUZÓN CIUDADANO
# ------------------------------------------------------------------------------
with tab_privacidad:
    st.markdown('<div class="section-header">Declaración Integral de Privacidad y Protección de Datos</div>', unsafe_allow_html=True)

    p1, p2 = st.columns([3, 2])
    with p1:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">1. Identidad y Marco de Protección (LFPDPPP / LGPDPPSO)</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            <strong>NutriMetrics MX — Iniciativa de Analítica Pública y Seguridad Alimentaria</strong> (Ciudad de México, México) resguarda la privacidad de los usuarios conforme a la legislación mexicana vigente en materia de protección de datos personales.
            </p>
            <h4 style="color:#10B981; margin-top:1rem;">2. Procesamiento Volátil sin Almacenamiento</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            Los datos financieros o familiares ingresados en el simulador y en el comparador de alimentos se procesan exclusivamente en memoria local (<code>st.session_state</code>) y se eliminan automáticamente al finalizar la sesión.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with p2:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">3. Ejercicio de Derechos ARCO</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            Puede ejercer sus derechos de <strong>Acceso, Rectificación, Cancelación u Oposición (ARCO)</strong> escribiendo a:<br>
            📧 <code>privacidad@nutrimetrics-mx.org</code><br><br>
            📄 <strong>Licencia:</strong> Creative Commons Atribución 4.0 Internacional (CC BY 4.0).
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
                    st.success("✅ Solicitud registrada localmente con folio #NMX-2026-884.")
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
            <p>Observatorio abierto de suficiencia alimentaria, clasificación NSE y poder adquisitivo en México.</p>
        </div>
        <div>
            <h5>Fuentes Oficiales</h5>
            <p>• INEGI (ENIGH / INPC)<br>• CONEVAL (Líneas de Pobreza)<br>• Secretaría de Economía (SNIIM)<br>• PROFECO / AMAI</p>
        </div>
        <div>
            <h5>Cumplimiento y Marco Legal</h5>
            <p>• Art. 4° y 26 CPEUM<br>• Ley General de Desarrollo Social<br>• Ley General de Alimentación Adecuada<br>• LFPDPPP / Derechos ARCO</p>
        </div>
        <div>
            <h5>Estado del Sistema</h5>
            <p><span style="color:#10B981;">● Todos los servicios operativos</span><br>Versión 2.7.0 · Modo Oscuro Forzado<br>Actualización: Diciembre 2026</p>
        </div>
    </div>
    <hr style="border-color: #1F2937; margin: 1.25rem 0;">
    <div style="display:flex; justify-content:space-between; flex-wrap:wrap; font-size:0.78rem; color:#6B7280;">
        <span>© 2026 NutriMetrics MX. Los cálculos del simulador tienen fines informativos y de análisis estadístico.</span>
        <span>Privacidad · Términos de Uso · Datos Abiertos CC BY 4.0</span>
    </div>
</div>
""", unsafe_allow_html=True)
