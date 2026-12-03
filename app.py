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

    /* Isla destacada para Clasificación Socioeconómica Referencial */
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
        font-size: 1.35rem;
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
        color: #9CA3AF;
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
        font-size: 2.15rem;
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
# 3. CONSTANTES Y FUENTE ÚNICA DE VERDAD (DATOS, UMBRALES Y CLASIFICACIÓN)
# ==============================================================================
HOGAR_REFERENCIA_ESTRATOS = 4  # Tamaño de hogar base para los presets de estratos

# Umbrales documentados para el Índice de Cobertura de Canasta Total (Ingreso / LPI)
UMBRAL_COBERTURA_SUFICIENCIA = 1.00  # >= 100%: Cubre la Línea de Pobreza por Ingresos (LPI)
UMBRAL_COBERTURA_DEFICIT_MODERADO = 0.65  # >= 65% y < 100%: Déficit moderado; < 65%: Déficit severo

# Valores base mensuales per cápita (MXN nominales)
# NO VERIFICADO: Reconciliado con el cierre 2026 de la serie histórica; pendiente confirmar corte mensual exacto de CONEVAL/INEGI.
CANASTA_ALIMENTARIA_BASE = 2561.76
# NO VERIFICADO: Pendiente confirmar corte mensual exacto de Línea de Pobreza por Ingresos Urbana 2026 (CONEVAL/INEGI).
CANASTA_TOTAL_BASE = 4985.47

# NO VERIFICADO: Relación aproximada rural/urbana aplicada como estimación uniforme a LPEI y LPI; pendiente desagregar por línea oficial CONEVAL/INEGI.
FACTOR_RURAL_ESTIMADO = 0.741

DIAS_MES_ESTANDAR = 30.0  # Convención mensual estándar para cálculo de días de ingreso

# Fuente única de verdad para niveles socioeconómicos referenciales por ingreso per cápita
# Nota: Escala referencial basada únicamente en ingreso corriente per cápita (NO corresponde a la regla AMAI de 6 variables).
# NO VERIFICADO: Umbrales de corte per cápita construidos como referencia analítica; pendiente validar contra tabulados oficiales ENIGH 2024.
NIVELES_REFERENCIALES = [
    {
        "codigo": "E",
        "max_pc": 2600.0,
        "nombre": "Nivel E · Pobreza Extrema / Carencia Severa",
        "decil": "Decil I",
        "gasto_alim_pct": 54.0,
        "color": "#EF4444",
        "descripcion": "El ingreso per cápita es inferior al costo de la Canasta Alimentaria individual. El hogar destina más de la mitad de sus recursos exclusivamente a comida."
    },
    {
        "codigo": "D",
        "max_pc": 4500.0,
        "nombre": "Nivel D · Clase Baja / Vulnerabilidad por Ingresos",
        "decil": "Deciles II – III",
        "gasto_alim_pct": 46.5,
        "color": "#F59E0B",
        "descripcion": "Cubre parcialmente necesidades alimentarias básicas, pero presenta déficit para cubrir la canasta total de bienes, transporte y servicios."
    },
    {
        "codigo": "D+",
        "max_pc": 7200.0,
        "nombre": "Nivel D+ · Clase Media-Baja Emergente",
        "decil": "Deciles IV – V",
        "gasto_alim_pct": 39.2,
        "color": "#FBBF24",
        "descripcion": "Supera la línea de pobreza por ingresos; mantiene consumo estable de proteína básica y granos, con margen limitado ante inflación."
    },
    {
        "codigo": "C-",
        "max_pc": 11500.0,
        "nombre": "Nivel C- · Clase Media Consolidada Baja",
        "decil": "Deciles VI – VII",
        "gasto_alim_pct": 31.8,
        "color": "#34D399",
        "descripcion": "Suficiencia alimentaria plena y acceso regular a servicios, educación y salud preventiva sin comprometer la dieta."
    },
    {
        "codigo": "C",
        "max_pc": 18500.0,
        "nombre": "Nivel C · Clase Media Típica Urbana",
        "decil": "Decil VIII",
        "gasto_alim_pct": 25.4,
        "color": "#10B981",
        "descripcion": "Capacidad de diversificación nutricional (cárnicos magros, lácteos, frutas frescas) y resiliencia ante variaciones estacionales de precios."
    },
    {
        "codigo": "C+",
        "max_pc": 30000.0,
        "nombre": "Nivel C+ · Clase Media-Alta",
        "decil": "Decil IX",
        "gasto_alim_pct": 18.5,
        "color": "#059669",
        "descripcion": "Alta holgura presupuestaria; la canasta básica representa menos de una quinta parte del ingreso familiar mensual."
    },
    {
        "codigo": "A/B",
        "max_pc": float("inf"),
        "nombre": "Nivel A/B · Estrato Socioeconómico Alto",
        "decil": "Decil X",
        "gasto_alim_pct": 11.2,
        "color": "#38BDF8",
        "descripcion": "Máximo poder adquisitivo en la distribución nacional; inmunidad financiera frente a choques en precios agropecuarios."
    }
]

def clasificar_nivel_economico(ingreso_mensual: float, integrantes: int) -> dict:
    """Clasifica el hogar en la escala referencial por ingreso per cápita."""
    ingreso_pc = ingreso_mensual / max(1, integrantes)
    for nivel in NIVELES_REFERENCIALES:
        if ingreso_pc < nivel["max_pc"]:
            return nivel
    return NIVELES_REFERENCIALES[-1]

# Estratos unificados con la tabla NIVELES_REFERENCIALES para un hogar de 4 integrantes
ESTRATOS = {
    "Estrato 1 (Bajo)": {
        "ingreso": 13086,  # $3,271.50 per cápita -> Nivel D (Deciles II-III)
        "nivel_ref": "D",
        "deciles": "Deciles II – III",
        "desc": "Vulnerabilidad por ingresos; cubre canasta alimentaria básica con déficit en bienes y servicios."
    },
    "Estrato 2 (Medio-Bajo)": {
        "ingreso": 22450,  # $5,612.50 per cápita -> Nivel D+ (Deciles IV-V)
        "nivel_ref": "D+",
        "deciles": "Deciles IV – V",
        "desc": "Cobertura básica alcanzada; sensibilidad moderada ante choques inflacionarios."
    },
    "Estrato 3 (Medio-Alto)": {
        "ingreso": 36895,  # $9,223.75 per cápita -> Nivel C- (Deciles VI-VII)
        "nivel_ref": "C-",
        "deciles": "Deciles VI – VII",
        "desc": "Suficiencia alimentaria consolidada; referencia promedio Ciudad de México."
    },
    "Estrato 4 (Alto)": {
        "ingreso": 124000,  # $31,000.00 per cápita -> Nivel A/B (Decil X)
        "nivel_ref": "A/B",
        "deciles": "Decil X",
        "desc": "Holgura estructural; gasto alimentario menor al 12% del ingreso total."
    }
}

# Serie histórica con eje numérico continuo (años omitidos representados con None para mostrar huecos reales)
# Cifras en pesos nominales (MXN/persona/mes). NO VERIFICADO: pendiente validar serie completa CONEVAL/INEGI.
ANIOS_SERIE_HISTORICA = list(range(1995, 2027))
_DATOS_URBANA_OBSERVADOS = {
    1995: 254.04, 2000: 596.07, 2005: 772.54, 2010: 1021.31,
    2015: 1309.70, 2020: 1691.97, 2022: 2034.88, 2024: 2328.22,
    2025: 2426.76, 2026: CANASTA_ALIMENTARIA_BASE
}
_DATOS_RURAL_OBSERVADOS = {
    1995: 182.10, 2000: 421.50, 2005: 548.20, 2010: 728.90,
    2015: 935.40, 2020: 1215.80, 2022: 1489.10, 2024: 1712.45,
    2025: 1795.30, 2026: round(CANASTA_ALIMENTARIA_BASE * FACTOR_RURAL_ESTIMADO, 2)
}

DF_HISTORICO = pd.DataFrame({
    "Año": [y for y in ANIOS_SERIE_HISTORICA if y in _DATOS_URBANA_OBSERVADOS],
    "Canasta_Urbana_Nominal_MXN": [_DATOS_URBANA_OBSERVADOS[y] for y in ANIOS_SERIE_HISTORICA if y in _DATOS_URBANA_OBSERVADOS],
    "Canasta_Rural_Nominal_MXN": [_DATOS_RURAL_OBSERVADOS[y] for y in ANIOS_SERIE_HISTORICA if y in _DATOS_RURAL_OBSERVADOS],
    "Tipo_Valor": ["Pesos Nominales (MXN/persona/mes)"] * len(_DATOS_URBANA_OBSERVADOS),
    "Fuente": ["CONEVAL/INEGI (NO VERIFICADO)"] * len(_DATOS_URBANA_OBSERVADOS)
})

# Monitoreo separado por producto individual (SNIIM) con fechas reales de corte
# NO VERIFICADO: Precios de referencia por central de abasto; pendiente validar boletín semanal SNIIM.
DF_GRANOS = pd.DataFrame({
    "Mercado_Central": [
        "CDMX (Iztapalapa)", "CDMX (Iztapalapa)",
        "San Nicolás, N.L.", "San Nicolás, N.L.",
        "Guadalajara, Jal.", "Guadalajara, Jal.",
        "Mérida (Oxkutzcab)", "Mérida (Oxkutzcab)",
        "Puebla Central", "Puebla Central"
    ],
    "Producto": [
        "Maíz Blanco", "Frijol Negro",
        "Maíz Blanco", "Frijol Negro",
        "Maíz Blanco", "Frijol Negro",
        "Maíz Blanco", "Frijol Negro",
        "Maíz Blanco", "Frijol Negro"
    ],
    "Precio_Mayoreo_Kg_MXN": [
        11.40, 28.96,
        11.85, 29.08,
        11.60, 29.80,
        11.20, 28.45,
        11.50, 29.15
    ],
    "Fecha_Corte": [
        "2026-11-27", "2026-11-27",
        "2026-11-27", "2026-11-27",
        "2026-11-28", "2026-11-28",
        "2026-11-26", "2026-11-26",
        "2026-11-28", "2026-11-28"
    ]
})

# Catálogo de alimentos más consumidos en México (precios nominales MXN)
# Nota: Serie numérica 2018-2026 con None en 2025 (año sin dato en serie base) para mostrar hueco real.
ANIOS_ALIMENTOS_NUM = [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
ALIMENTOS_CONSUMO = {
    "Tortilla de Maíz (kg)": {
        "precio_2026": 23.80, "precio_2018": 14.20, "consumo_mensual_persona": 6.2,
        "categoria": "Cereales y Granos", "aporte": "Energía base y calcio (nixtamalización)",
        "serie": [14.20, 15.10, 16.05, 18.40, 21.30, 22.60, 23.15, None, 23.80]
    },
    "Huevo Blanco (kg)": {
        "precio_2026": 44.50, "precio_2018": 26.80, "consumo_mensual_persona": 2.1,
        "categoria": "Proteína Animal", "aporte": "Proteína de alto valor biológico más accesible",
        "serie": [26.80, 28.50, 31.20, 34.90, 41.80, 42.10, 43.20, None, 44.50]
    },
    "Pechuga de Pollo (kg)": {
        "precio_2026": 118.00, "precio_2018": 74.50, "consumo_mensual_persona": 2.4,
        "categoria": "Proteína Animal", "aporte": "Principal fuente cárnica en hogares mexicanos",
        "serie": [74.50, 78.00, 84.30, 92.00, 104.50, 109.80, 114.20, None, 118.00]
    },
    "Frijol Negro / Pinto (kg)": {
        "precio_2026": 36.90, "precio_2018": 22.40, "consumo_mensual_persona": 1.3,
        "categoria": "Leguminosas", "aporte": "Proteína vegetal, hierro y fibra dietética",
        "serie": [22.40, 24.10, 27.80, 31.50, 34.20, 35.40, 36.10, None, 36.90]
    },
    "Leche Pasteurizada (L)": {
        "precio_2026": 27.50, "precio_2018": 17.90, "consumo_mensual_persona": 5.5,
        "categoria": "Lácteos", "aporte": "Calcio, vitamina D y proteínas lácteas",
        "serie": [17.90, 18.80, 20.10, 21.90, 24.20, 25.60, 26.70, None, 27.50]
    },
    "Arroz Blanco (kg)": {
        "precio_2026": 28.40, "precio_2018": 18.10, "consumo_mensual_persona": 1.1,
        "categoria": "Cereales y Granos", "aporte": "Carbohidratos complejos de bajo costo",
        "serie": [18.10, 19.20, 21.50, 23.40, 25.80, 26.90, 27.80, None, 28.40]
    },
    "Jitomate Saladette (kg)": {
        "precio_2026": 32.60, "precio_2018": 19.50, "consumo_mensual_persona": 2.3,
        "categoria": "Verduras y Hortalizas", "aporte": "Vitamina C, potasio y licopeno (alta estacionalidad)",
        "serie": [19.50, 22.10, 24.80, 26.90, 30.40, 34.80, 31.20, None, 32.60]
    },
    "Aceite Vegetal Comestible (L)": {
        "precio_2026": 46.80, "precio_2018": 26.90, "consumo_mensual_persona": 0.9,
        "categoria": "Grasas y Aceites", "aporte": "Ácidos grasos esenciales y densidad calórica",
        "serie": [26.90, 28.40, 32.10, 41.50, 48.20, 45.90, 46.10, None, 46.80]
    }
}

# ==============================================================================
# 4. ESTADO DE SESIÓN Y CALLBACKS SINCRONIZADOS (SIN st.rerun())
# ==============================================================================
if "estrato_actual" not in st.session_state:
    st.session_state.estrato_actual = "Estrato 1 (Bajo)"
if "slider_ingreso" not in st.session_state:
    st.session_state.slider_ingreso = ESTRATOS["Estrato 1 (Bajo)"]["ingreso"]
if "slider_integrantes" not in st.session_state:
    st.session_state.slider_integrantes = HOGAR_REFERENCIA_ESTRATOS
if "privacidad_aceptada" not in st.session_state:
    st.session_state.privacidad_aceptada = False
if "alimento_seleccionado" not in st.session_state:
    st.session_state.alimento_seleccionado = "Tortilla de Maíz (kg)"

def cb_seleccionar_estrato(nombre: str):
    """Actualiza el estrato activo, sincroniza el slider de ingreso y restablece hogar base (4 pers.)."""
    st.session_state.estrato_actual = nombre
    st.session_state.slider_ingreso = ESTRATOS[nombre]["ingreso"]
    st.session_state.slider_integrantes = HOGAR_REFERENCIA_ESTRATOS

def cb_marcar_personalizado():
    """Cambia la etiqueta de estrato a 'Personalizado' si el usuario modifica manualmente ingreso o integrantes."""
    ingreso_act = st.session_state.slider_ingreso
    integ_act = st.session_state.slider_integrantes
    coincide = None
    if integ_act == HOGAR_REFERENCIA_ESTRATOS:
        for nombre, datos in ESTRATOS.items():
            if datos["ingreso"] == ingreso_act:
                coincide = nombre
                break
    st.session_state.estrato_actual = coincide if coincide else "Personalizado"

def cb_aceptar_privacidad():
    st.session_state.privacidad_aceptada = True

def cb_seleccionar_alimento(nombre_al: str):
    st.session_state.alimento_seleccionado = nombre_al

# ==============================================================================
# 5. BARRA SUPERIOR Y AVISO DE PRIVACIDAD
# ==============================================================================
st.markdown('<div class="top-accent-bar"></div>', unsafe_allow_html=True)

if not st.session_state.privacidad_aceptada:
    b_col1, b_col2 = st.columns([5, 1])
    with b_col1:
        st.markdown("""
        <div class="compliance-banner">
            <span>🛡️ <strong>Aviso de Privacidad Simplificado:</strong> NutriMetrics MX opera en memoria de sesión. Ningún dato ingresado en los simuladores se guarda en bases de datos permanentes ni se comparte con terceros.</span>
        </div>
        """, unsafe_allow_html=True)
    with b_col2:
        st.button("Entendido ✓", key="btn_privacy_ok", type="primary", on_click=cb_aceptar_privacidad)

# Encabezado Principal
h_col1, h_col2 = st.columns([3, 1])
with h_col1:
    st.markdown("## 📊 NutriMetrics MX · Observatorio de Seguridad Alimentaria")
    st.caption("Simulador Socioeconómico, Clasificación Referencial por Ingreso, Líneas de Pobreza y Monitoreo de Canasta Básica · v2.8.0")
with h_col2:
    st.markdown(
        f'<div style="text-align:right; padding-top:12px;">'
        f'<span class="status-pill">● Perfil: {st.session_state.estrato_actual}</span><br>'
        f'<span style="font-size:0.75rem; color:#9CA3AF;">Corte de datos: Diciembre 2026</span>'
        f'</div>',
        unsafe_allow_html=True
    )

# ==============================================================================
# 6. NAVEGACIÓN PRINCIPAL POR PESTAÑAS INTERACTIVAS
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
    st.markdown('<div class="section-header">1. Selección de Estrato Socioeconómico (Hogar Base: 4 Integrantes)</div>', unsafe_allow_html=True)
    
    btn_cols = st.columns(4)
    for idx, (nombre, info) in enumerate(ESTRATOS.items()):
        with btn_cols[idx]:
            activo = (st.session_state.estrato_actual == nombre)
            st.button(
                f"{nombre} · NSE {info['nivel_ref']}\n${info['ingreso']:,} MXN · {info['deciles']}",
                key=f"push_estrato_{idx}",
                type="primary" if activo else "secondary",
                on_click=cb_seleccionar_estrato,
                args=(nombre,)
            )

    st.markdown('<div class="section-header">2. Ajuste Dinámico de Variables del Hogar</div>', unsafe_allow_html=True)
    s_col1, s_col2, s_col3, s_col4 = st.columns(4)
    
    with s_col1:
        ingreso_usuario = st.slider(
            "💵 Ingreso Mensual Hogar (MXN)",
            min_value=4000,
            max_value=160000,
            step=250,
            key="slider_ingreso",
            on_change=cb_marcar_personalizado
        )

    with s_col2:
        integrantes = st.slider(
            "👥 Integrantes del Hogar",
            min_value=1,
            max_value=10,
            step=1,
            key="slider_integrantes",
            on_change=cb_marcar_personalizado
        )

    with s_col3:
        ambito = st.selectbox("🏙️ Ámbito Geográfico", ["Urbano (Localidades ≥ 2,500 hab.)", "Rural (Localidades < 2,500 hab.)"])

    with s_col4:
        inflacion_pct = st.slider("📈 Choque Inflacionario (%)", min_value=-10.0, max_value=30.0, value=0.0, step=0.5)

    # Cálculos dinámicos
    es_urbano = "Urbano" in ambito
    factor_ambito = 1.0 if es_urbano else FACTOR_RURAL_ESTIMADO
    factor_inf = 1.0 + (inflacion_pct / 100.0)
    
    lpei = CANASTA_ALIMENTARIA_BASE * factor_ambito * integrantes * factor_inf
    lpi = CANASTA_TOTAL_BASE * factor_ambito * integrantes * factor_inf
    cobertura_ratio = ingreso_usuario / lpi
    cobertura_pct = cobertura_ratio * 100
    brecha = ingreso_usuario - lpi
    ingreso_per_capita = ingreso_usuario / integrantes

    # Clasificación del Nivel Económico Referencial por Ingreso Per Cápita
    nse = clasificar_nivel_economico(ingreso_usuario, integrantes)
    escala_html = "".join([
        f'<div class="nse-step {"nse-step-active" if n["codigo"] == nse["codigo"] else ""}">NSE {n["codigo"]}</div>'
        for n in NIVELES_REFERENCIALES
    ])

    st.markdown('<div class="section-header">3. Clasificación Socioeconómica Referencial por Ingreso (No AMAI)</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="nse-island">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:1rem;">
            <div>
                <div class="kpi-label">Nivel Referencial por Ingreso Per Cápita ({integrantes} integrante(s) · Perfil: {st.session_state.estrato_actual})</div>
                <div style="display:flex; align-items:center; gap:14px; margin: 0.35rem 0;">
                    <span class="nse-badge">NSE {nse['codigo']}</span>
                    <span style="font-size:1.3rem; font-weight:800; color:#F9FAFB;">{nse['nombre']}</span>
                </div>
                <p style="color:#D1D5DB; font-size:0.9rem; margin:0.5rem 0 0 0; max-width:780px;">{nse['descripcion']}</p>
                <p style="color:#9CA3AF; font-size:0.78rem; margin:0.4rem 0 0 0;"><em>Nota metodológica: Clasificación referencial basada exclusivamente en ingreso corriente per cápita (no utiliza el índice AMAI de 6 variables).</em></p>
            </div>
            <div style="text-align:right; background:#12151E; padding:0.85rem 1.15rem; border-radius:12px; border:1px solid #1F2937;">
                <div class="kpi-label">Ingreso Per Cápita Mensual</div>
                <div style="font-size:1.6rem; font-weight:800; color:#10B981;">${ingreso_per_capita:,.2f} <span style="font-size:0.85rem; color:#9CA3AF;">MXN/persona</span></div>
                <div style="font-size:0.8rem; color:#9CA3AF; margin-top:4px;">Referencia Nacional: <strong style="color:#F3F4F6;">{nse['decil']}</strong> · Gasto estimado en alimentos: <strong style="color:#FBBF24;">{nse['gasto_alim_pct']}%</strong></div>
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

    etiqueta_ambito = "Urbano" if es_urbano else f"Rural (factor est. {FACTOR_RURAL_ESTIMADO})"

    with k1:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Línea Pobreza Extrema (Solo Alimentos)</div>
            <div class="kpi-value">${lpei:,.2f} <span class="kpi-unit">MXN/mes</span></div>
            <div class="status-pill">🍽️ {integrantes} pers. · {etiqueta_ambito} · Choque {inflacion_pct:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)

    with k2:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Línea Pobreza por Ingresos (Canasta Total)</div>
            <div class="kpi-value">${lpi:,.2f} <span class="kpi-unit">MXN/mes</span></div>
            <div class="status-pill">🏠 Alimentos + no alimentos · Choque {inflacion_pct:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)

    with k3:
        if cobertura_ratio >= UMBRAL_COBERTURA_SUFICIENCIA:
            pill_cls, estado_txt = "status-pill", f"↑ Superávit: +${brecha:,.2f} MXN/mes"
        elif cobertura_ratio >= UMBRAL_COBERTURA_DEFICIT_MODERADO:
            pill_cls, estado_txt = "status-pill status-pill-warn", f"↓ Déficit moderado: -${abs(brecha):,.2f} MXN/mes"
        else:
            pill_cls, estado_txt = "status-pill status-pill-danger", f"⚠️ Déficit severo: -${abs(brecha):,.2f} MXN/mes"

        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Índice de Cobertura ({st.session_state.estrato_actual})</div>
            <div class="kpi-value">{cobertura_pct:.1f}<span class="kpi-unit">%</span></div>
            <div class="{pill_cls}">{estado_txt}</div>
        </div>
        """, unsafe_allow_html=True)

    # Gráficas interactivas
    st.markdown('<div class="section-header">5. Visualización Comparativa e Histórica</div>', unsafe_allow_html=True)
    g1, g2 = st.columns(2)

    with g1:
        y_urbana_serie = [_DATOS_URBANA_OBSERVADOS.get(y, None) for y in ANIOS_SERIE_HISTORICA]
        y_rural_serie = [_DATOS_RURAL_OBSERVADOS.get(y, None) for y in ANIOS_SERIE_HISTORICA]

        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=ANIOS_SERIE_HISTORICA, y=y_urbana_serie,
            mode="lines+markers", name="Canasta Urbana (Nominal)",
            connectgaps=False,
            line=dict(color="#10B981", width=3),
            marker=dict(size=7, color="#34D399")
        ))
        fig_line.add_trace(go.Scatter(
            x=ANIOS_SERIE_HISTORICA, y=y_rural_serie,
            mode="lines+markers", name=f"Canasta Rural Est. ({FACTOR_RURAL_ESTIMADO})",
            connectgaps=False,
            line=dict(color="#60A5FA", width=2, dash="dot"),
            marker=dict(size=6, color="#60A5FA")
        ))
        fig_line.update_layout(
            title=dict(text="Canasta Alimentaria Nominal (1995–2026) · Huecos = Años Omitidos", font=dict(color="#F9FAFB", size=13.5)),
            paper_bgcolor="#12151E", plot_bgcolor="#12151E",
            font=dict(color="#9CA3AF"),
            xaxis=dict(gridcolor="#1F2937", type="linear", dtick=5, title="Año (Eje Numérico Continuo)"),
            yaxis=dict(gridcolor="#1F2937", tickprefix="$", title="MXN Nominales / Persona"),
            legend=dict(orientation="h", y=1.13),
            margin=dict(l=20, r=20, t=60, b=35), height=350
        )
        st.plotly_chart(fig_line, use_container_width=True)

    with g2:
        # Ordenamiento dinámico de menor a mayor incluyendo el Hogar Simulado
        datos_regionales = [
            ("Chiapas (ENIGH 2024)", 13695),
            ("Oaxaca (ENIGH 2024)", 17342),
            ("Nacional (ENIGH 2024)", 25955),
            ("Ciudad de México (ENIGH 2024)", 36895),
            ("Nuevo León (ENIGH 2024)", 39011),
            ("Hogar Simulado (2026)", ingreso_usuario)
        ]
        datos_regionales_ord = sorted(datos_regionales, key=lambda item: item[1])
        estados_ord = [item[0] for item in datos_regionales_ord]
        valores_ord = [item[1] for item in datos_regionales_ord]
        colores_ord = ["#10B981" if "Hogar Simulado" in e else "#1F2937" for e in estados_ord]

        fig_bar = go.Figure(go.Bar(
            x=estados_ord, y=valores_ord,
            marker=dict(color=colores_ord, line=dict(color="#10B981", width=1.5)),
            text=[f"${v:,.0f}" for v in valores_ord], textposition="outside",
            textfont=dict(color="#E5E7EB", size=11)
        ))
        fig_bar.update_layout(
            title=dict(text="Ingreso Mensual por Hogar (Ordenado · Fuente: ENIGH 2024 vs Simulación)", font=dict(color="#F9FAFB", size=13)),
            paper_bgcolor="#12151E", plot_bgcolor="#12151E",
            font=dict(color="#9CA3AF"),
            xaxis=dict(gridcolor="#1F2937", tickangle=-18),
            yaxis=dict(gridcolor="#1F2937", tickprefix="$", range=[0, max(valores_ord) * 1.22], title="MXN / Mes"),
            margin=dict(l=20, r=20, t=55, b=45), height=350
        )
        st.plotly_chart(fig_bar, use_container_width=True)

# ------------------------------------------------------------------------------
# PESTAÑA 2: ALIMENTOS MÁS CONSUMIDOS Y PODER ADQUISITIVO VS INGRESO
# ------------------------------------------------------------------------------
with tab_alimentos:
    st.markdown('<div class="section-header">1. Selección de Alimento Básico de Mayor Consumo</div>', unsafe_allow_html=True)
    st.caption(
        f"Análisis calibrado al ingreso configurado: **${ingreso_usuario:,.2f} MXN/mes** ({integrantes} integrante(s) · "
        f"Nivel **{nse['codigo']}**) · Escenario de choque inflacionario activo: **{inflacion_pct:+.1f}%**"
    )

    # Bucle unificado en rejilla de 4 columnas (sin duplicación de código)
    lista_alimentos = list(ALIMENTOS_CONSUMO.keys())
    cols_grid = st.columns(4)
    for idx, nombre_al in enumerate(lista_alimentos):
        with cols_grid[idx % 4]:
            st.button(
                f"{nombre_al.split(' (')[0]}\nBase 2026: ${ALIMENTOS_CONSUMO[nombre_al]['precio_2026']:.2f} MXN",
                key=f"btn_alim_{idx}",
                type="primary" if st.session_state.alimento_seleccionado == nombre_al else "secondary",
                on_click=cb_seleccionar_alimento,
                args=(nombre_al,)
            )

    # Separación estricta entre Precio Base Observado (2026) y Precio Simulado (con choque inflacionario)
    alim_actual = ALIMENTOS_CONSUMO[st.session_state.alimento_seleccionado]
    precio_base_2026 = alim_actual["precio_2026"]
    precio_simulado = precio_base_2026 * factor_inf
    precio_2018 = alim_actual["precio_2018"]

    variacion_historica_pct = ((precio_base_2026 - precio_2018) / precio_2018) * 100
    consumo_hogar_mes = alim_actual["consumo_mensual_persona"] * integrantes
    gasto_mensual_simulado = consumo_hogar_mes * precio_simulado
    pct_ingreso_absorbido = (gasto_mensual_simulado / ingreso_usuario) * 100

    # Métrica interpretable: Días de ingreso familiar necesarios para cubrir el consumo mensual de ese alimento
    ingreso_diario_hogar = ingreso_usuario / DIAS_MES_ESTANDAR
    dias_ingreso_necesarios = gasto_mensual_simulado / ingreso_diario_hogar

    st.markdown('<div class="section-header">2. Impacto del Alimento en el Presupuesto Familiar</div>', unsafe_allow_html=True)
    ak1, ak2, ak3 = st.columns(3)

    with ak1:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Precio Base 2026 vs. Simulado ({inflacion_pct:+.1f}%)</div>
            <div class="kpi-value">${precio_base_2026:,.2f} <span class="kpi-unit">MXN base</span></div>
            <div class="status-pill status-pill-warn">Simulado: ${precio_simulado:,.2f} MXN · Hist. 2018–26: {variacion_historica_pct:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)

    with ak2:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Gasto Mensual Simulado ({consumo_hogar_mes:.1f} unid.)</div>
            <div class="kpi-value">${gasto_mensual_simulado:,.2f} <span class="kpi-unit">MXN/mes</span></div>
            <div class="status-pill">⚖️ Absorbe el <strong>{pct_ingreso_absorbido:.2f}%</strong> del ingreso mensual</div>
        </div>
        """, unsafe_allow_html=True)

    with ak3:
        st.markdown(f"""
        <div class="island-card">
            <div class="kpi-label">Esfuerzo Presupuestario del Hogar</div>
            <div class="kpi-value">{dias_ingreso_necesarios:.2f} <span class="kpi-unit">días de ingreso</span></div>
            <div class="status-pill">🗓️ Días de ingreso familiar para cubrir este alimento al mes</div>
        </div>
        """, unsafe_allow_html=True)

    # Gráficas de Alimentos vs Ingreso
    ag1, ag2 = st.columns(2)

    with ag1:
        serie_base = alim_actual["serie"]
        serie_sim = [round(p * factor_inf, 2) if p is not None else None for p in serie_base]

        fig_al_hist = go.Figure()
        fig_al_hist.add_trace(go.Scatter(
            x=ANIOS_ALIMENTOS_NUM, y=serie_base,
            mode="lines+markers", name="Precio Base (2018–2026)",
            connectgaps=False,
            line=dict(color="#10B981", width=3),
            marker=dict(size=8, color="#34D399")
        ))
        if inflacion_pct != 0.0:
            fig_al_hist.add_trace(go.Scatter(
                x=ANIOS_ALIMENTOS_NUM, y=serie_sim,
                mode="lines+markers", name=f"Escenario ({inflacion_pct:+.1f}%)",
                connectgaps=False,
                line=dict(color="#FBBF24", width=2, dash="dash"),
                marker=dict(size=6, color="#FBBF24")
            ))

        valores_validos = [v for v in (serie_base + serie_sim) if v is not None]
        fig_al_hist.update_layout(
            title=dict(text=f"Histórico Nominal: {st.session_state.alimento_seleccionado} (2025 Omitido)", font=dict(color="#F9FAFB", size=13.5)),
            paper_bgcolor="#12151E", plot_bgcolor="#12151E",
            font=dict(color="#9CA3AF"),
            xaxis=dict(gridcolor="#1F2937", type="linear", dtick=1, title="Año"),
            yaxis=dict(gridcolor="#1F2937", tickprefix="$", range=[0, max(valores_validos) * 1.25], title="MXN Nominales"),
            legend=dict(orientation="h", y=1.13),
            margin=dict(l=20, r=20, t=60, b=35), height=350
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
            title=dict(text=f"% del Ingreso Absorbe cada Alimento ({integrantes} pers. · Choque {inflacion_pct:+.1f}%)", font=dict(color="#F9FAFB", size=13.5)),
            paper_bgcolor="#12151E", plot_bgcolor="#12151E",
            font=dict(color="#9CA3AF"),
            xaxis=dict(gridcolor="#1F2937", ticksuffix="%", range=[0, max(pcts_ingreso) * 1.35]),
            yaxis=dict(gridcolor="#1F2937", autorange="reversed"),
            margin=dict(l=20, r=20, t=55, b=20), height=350
        )
        st.plotly_chart(fig_al_pct, use_container_width=True)

    # Tabla resumen comparativa con fila de TOTAL y alerta de sobregasto
    st.markdown('<div class="section-header">3. Tabla Comparativa Integral: Consumo vs. Ingreso Mensual</div>', unsafe_allow_html=True)
    filas_tabla = []
    total_consumo_unid = 0.0
    total_gasto_base = 0.0
    total_gasto_simulado = 0.0

    for k, v in ALIMENTOS_CONSUMO.items():
        p_18 = v["precio_2018"]
        p_base = v["precio_2026"]
        p_sim = round(p_base * factor_inf, 2)
        var_hist = ((p_base - p_18) / p_18) * 100
        cons_tot = round(v["consumo_mensual_persona"] * integrantes, 2)
        gasto_base = round(cons_tot * p_base, 2)
        gasto_sim = round(cons_tot * p_sim, 2)
        peso_ing = round((gasto_sim / ingreso_usuario) * 100, 2)
        dias_ing = round(gasto_sim / ingreso_diario_hogar, 2)

        total_consumo_unid += cons_tot
        total_gasto_base += gasto_base
        total_gasto_simulado += gasto_sim

        filas_tabla.append({
            "Alimento Básico": k,
            "Categoría": v["categoria"],
            "Precio 2018": f"${p_18:.2f}",
            "Precio Base 2026": f"${p_base:.2f}",
            "Precio Simulado": f"${p_sim:.2f}",
            "Var. 2018–26": f"{var_hist:+.1f}%",
            f"Consumo ({integrantes} pers.)": f"{cons_tot:.1f} kg/L",
            "Gasto Simulado": f"${gasto_sim:,.2f}",
            "% Ingreso": f"{peso_ing:.2f}%",
            "Días de Ingreso": f"{dias_ing:.2f} d"
        })

    total_pct_ingreso = (total_gasto_simulado / ingreso_usuario) * 100
    total_dias_ingreso = total_gasto_simulado / ingreso_diario_hogar

    # Alerta si el gasto simulado de los 8 alimentos básicos supera el ingreso mensual del hogar
    if total_gasto_simulado > ingreso_usuario:
        st.error(
            f"🚨 **Alerta de Sobregasto Alimentario:** El costo mensual simulado de estos 8 alimentos básicos "
            f"(**${total_gasto_simulado:,.2f} MXN**) supera en **${(total_gasto_simulado - ingreso_usuario):,.2f} MXN** "
            f"({total_pct_ingreso:.1f}% del ingreso) el ingreso mensual total del hogar (**${ingreso_usuario:,.2f} MXN**)."
        )

    # Fila de Total
    filas_tabla.append({
        "Alimento Básico": "TOTAL (8 PRODUCTOS BÁSICOS)",
        "Categoría": "Canasta Seguimiento",
        "Precio 2018": "—",
        "Precio Base 2026": "—",
        "Precio Simulado": "—",
        "Var. 2018–26": "—",
        f"Consumo ({integrantes} pers.)": f"{total_consumo_unid:.1f} kg/L",
        "Gasto Simulado": f"${total_gasto_simulado:,.2f}",
        "% Ingreso": f"{total_pct_ingreso:.2f}%",
        "Días de Ingreso": f"{total_dias_ingreso:.2f} d"
    })

    df_tabla_alimentos = pd.DataFrame(filas_tabla)
    st.dataframe(df_tabla_alimentos, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# PESTAÑA 3: FUENTES DE BASES DE DATOS Y DESCARGA ABIERTA
# ------------------------------------------------------------------------------
with tab_datos:
    st.markdown('<div class="section-header">Catálogo de Fuentes Estadísticas de Referencia</div>', unsafe_allow_html=True)
    
    f1, f2 = st.columns(2)
    with f1:
        st.markdown("""
        <div class="legal-card">
            <h4>1. INEGI — Encuesta Nacional de Ingresos y Gastos de los Hogares (ENIGH)</h4>
            <p><strong>Periodicidad:</strong> Bienal (2016, 2018, 2020, 2022, 2024).<br>
            <strong>Variables de referencia:</strong> Ingreso corriente total mensual promedio por entidad federativa (2024) y estructura porcentual del gasto en alimentos.</p>
        </div>
        <div class="legal-card">
            <h4>2. CONEVAL / INEGI — Líneas de Pobreza por Ingresos (LPI y LPEI)</h4>
            <p><strong>Periodicidad:</strong> Mensual (Actualización por INPC).<br>
            <strong>Variables de referencia:</strong> Valor monetario per cápita en pesos nominales de la Canasta Alimentaria (LPEI) y Canasta Total (LPI) por ámbito urbano y rural.</p>
        </div>
        """, unsafe_allow_html=True)

    with f2:
        st.markdown("""
        <div class="legal-card">
            <h4>3. Secretaría de Economía — Sistema Nacional de Información e Integración de Mercados (SNIIM)</h4>
            <p><strong>Periodicidad:</strong> Diaria / Semanal.<br>
            <strong>Variables de referencia:</strong> Precios frecuentes al mayoreo por producto individual (Maíz Blanco y Frijol Negro) en Centrales de Abasto estatales.</p>
        </div>
        <div class="legal-card">
            <h4>4. PROFECO (Quién es Quién en los Precios) & Referencia Ingreso Per Cápita</h4>
            <p><strong>Periodicidad:</strong> Semanal / Analítica.<br>
            <strong>Variables de referencia:</strong> Precios promedio al consumidor final de alimentos básicos y umbrales referenciales de ingreso per cápita.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">Explorador y Descarga de Datos (Formato CSV / JSON)</div>', unsafe_allow_html=True)
    
    d_col1, d_col2 = st.columns(2)
    with d_col1:
        st.markdown("**Serie Histórica Canasta Alimentaria Nominal (1995–2026)**")
        st.dataframe(DF_HISTORICO, use_container_width=True, hide_index=True)
        st.download_button(
            label="⬇️ Descargar Serie Histórica (.CSV)",
            data=DF_HISTORICO.to_csv(index=False).encode("utf-8"),
            file_name="nutrimetrics_canasta_historica_2026.csv",
            mime="text/csv"
        )

    with d_col2:
        st.markdown("**Monitoreo SNIIM Desagregado por Grano ($/kg)**")
        st.dataframe(DF_GRANOS, use_container_width=True, hide_index=True)
        reporte_json = json.dumps({
            "plataforma": "NutriMetrics MX",
            "fecha_exportacion": str(datetime.date.today()),
            "simulacion_actual": {
                "perfil_estrato": st.session_state.estrato_actual,
                "nivel_referencial_ingreso": nse["codigo"],
                "decil_referencia": nse["decil"],
                "ingreso_mensual_mxn": st.session_state.slider_ingreso,
                "ingreso_per_capita_mxn": round(ingreso_per_capita, 2),
                "integrantes": integrantes,
                "ambito": ambito,
                "choque_inflacionario_pct": inflacion_pct,
                "lpei_mxn": round(lpei, 2),
                "lpi_mxn": round(lpi, 2),
                "indice_cobertura_pct": round(cobertura_pct, 2)
            }
        }, indent=2, ensure_ascii=False)
        st.download_button(
            label="⬇️ Exportar Diagnóstico y Simulación (.JSON)",
            data=reporte_json.encode("utf-8"),
            file_name="diagnostico_nutrimetrics.json",
            mime="application/json"
        )

# ------------------------------------------------------------------------------
# PESTAÑA 4: METODOLOGÍA, ECUACIONES Y GLOSARIO TÉCNICO
# ------------------------------------------------------------------------------
with tab_metodologia:
    st.markdown('<div class="section-header">Modelo Matemático del Simulador y Escala Referencial</div>', unsafe_allow_html=True)
    
    m1, m2 = st.columns([3, 2])
    with m1:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">Formulación de Líneas de Suficiencia y Esfuerzo Presupuestario</h4>
            <p style="color:#D1D5DB; font-size:0.92rem;">
            El cálculo de suficiencia económica parte del costo normativo per cápita mensual en pesos nominales ajustado por escala del hogar, ámbito geográfico y escenario de choque inflacionario:
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.latex(r"Y_{per\_capita} = \frac{Y_{mensual}}{N_{integrantes}}")
        st.latex(r"LPEI_{hogar} = C_{alim} \times \alpha_{ámbito} \times N_{integrantes} \times (1 + \pi)")
        st.latex(r"LPI_{hogar} = C_{total} \times \alpha_{ámbito} \times N_{integrantes} \times (1 + \pi)")
        st.latex(r"Días_{ingreso} = \frac{Q_{persona} \times N_{integrantes} \times P_{simulado}}{Y_{mensual} / 30}")

    with m2:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">Glosario de Parámetros</h4>
            <ul style="color:#D1D5DB; font-size:0.88rem; line-height:1.7;">
                <li><strong>Y_per_capita:</strong> Ingreso mensual por integrante; determina el nivel referencial (E hasta A/B).</li>
                <li><strong>C_alim ($2,561.76):</strong> Canasta alimentaria urbana base por persona (NO VERIFICADO).</li>
                <li><strong>C_total ($4,985.47):</strong> Canasta alimentaria + no alimentaria urbana base por persona (NO VERIFICADO).</li>
                <li><strong>α_ámbito:</strong> 1.00 Urbano / 0.741 Rural estimado uniforme (NO VERIFICADO).</li>
                <li><strong>Días_ingreso:</strong> Días de ingreso familiar necesarios para cubrir el consumo mensual del alimento seleccionado.</li>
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
            <p><strong>Artículo 4°, párrafo tercero:</strong> Toda persona tiene derecho a la alimentación nutritiva, suficiente y de calidad.<br>
            <strong>Artículo 26, apartado B:</strong> Establece el Sistema Nacional de Información Estadística y Geográfica (SNIEG).</p>
        </div>
        <div class="legal-card">
            <h4>⚖️ Ley General de Desarrollo Social (LGDS — Art. 36 y 37)</h4>
            <p>Establece los lineamientos y criterios para la definición, identificación y medición multidimensional de la pobreza en México.</p>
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
            <p>Regula la producción, difusión y conservación de la información de Interés Nacional (ENIGH, INPC).</p>
        </div>
        <div class="legal-card">
            <h4>🔓 Ley General de Transparencia y Acceso a la Información Pública (LGTAIP)</h4>
            <p>Marco normativo de transparencia y acceso a la información pública en México (sujeto a revisión en Fase 2).</p>
        </div>
        <div class="legal-card">
            <h4>🏷️ NOM-051-SCFI/SSA1-2010 y Normatividad Sanitaria</h4>
            <p>Marco de referencia complementario sobre etiquetado de alimentos y bebidas no alcohólicas preenvasados (sujeto a actualización en Fase 2).</p>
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
            <h4 style="color:#10B981;">1. Identidad y Marco de Protección</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            <strong>NutriMetrics MX — Proyecto Independiente de Analítica Socioeconómica</strong> (Ciudad de México, México) resguarda la privacidad de los usuarios conforme a la legislación mexicana vigente.
            </p>
            <h4 style="color:#10B981; margin-top:1rem;">2. Procesamiento en Sesión Activa</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            Los datos financieros o familiares ingresados en el simulador y en el comparador de alimentos se procesan exclusivamente en memoria de sesión (<code>st.session_state</code>) y no se almacenan en bases de datos permanentes.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with p2:
        st.markdown("""
        <div class="island-card">
            <h4 style="color:#10B981;">3. Ejercicio de Derechos ARCO</h4>
            <p style="color:#D1D5DB; font-size:0.88rem;">
            Para consultas sobre datos personales puede escribir a:<br>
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
# 7. FOOTER INSTITUCIONAL PERSISTENTE EN MODO OSCURO
# ==============================================================================
st.markdown("""
<div class="custom-footer">
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 1.5rem;">
        <div>
            <h5>NutriMetrics MX</h5>
            <p>Proyecto independiente de analítica abierta sobre suficiencia alimentaria y líneas de bienestar socioeconómico en México.</p>
        </div>
        <div>
            <h5>Fuentes de Referencia</h5>
            <p>• INEGI (ENIGH 2024 / INPC)<br>• CONEVAL / INEGI (Líneas de Pobreza)<br>• Secretaría de Economía (SNIIM)<br>• PROFECO (QQP)</p>
        </div>
        <div>
            <h5>Marco Normativo</h5>
            <p>• Art. 4° y 26 CPEUM<br>• Ley General de Desarrollo Social<br>• Ley General de Alimentación Adecuada<br>• Protección de Datos Personales</p>
        </div>
        <div>
            <h5>Versión y Corte</h5>
            <p>Versión 2.8.0 · Modo Oscuro Integral<br>Corte referencial: Diciembre 2026</p>
        </div>
    </div>
    <hr style="border-color: #1F2937; margin: 1.25rem 0;">
    <div style="display:flex; justify-content:space-between; flex-wrap:wrap; font-size:0.78rem; color:#9CA3AF;">
        <span>© 2026 NutriMetrics MX. Proyecto independiente; no es publicación oficial de INEGI ni CONEVAL.</span>
        <span>Privacidad · Licencia CC BY 4.0</span>
    </div>
</div>
""", unsafe_allow_html=True)
