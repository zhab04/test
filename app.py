"""Punto de entrada y orquestación de interfaz de NutriMetrics MX."""

import datetime
import json
import re
import uuid
from urllib.parse import quote

import pandas as pd
import streamlit as st

from config import (
    APP_TITLE,
    APP_VERSION,
    CORREO_CONTACTO_ARCO,
    DIAS_MES_ESTANDAR,
    FECHA_REVISION_LEGAL,
    HOGAR_REFERENCIA_ESTRATOS,
    SLIDER_INFLACION_MAX,
    SLIDER_INFLACION_MIN,
    SLIDER_INFLACION_STEP,
    SLIDER_INGRESO_MAX,
    SLIDER_INGRESO_MIN,
    SLIDER_INGRESO_STEP,
    SLIDER_INTEGRANTES_MAX,
    SLIDER_INTEGRANTES_MIN,
)
from domain.calculos import evaluar_alimento_hogar, simular_suficiencia_hogar
from domain.clasificador import (
    clasificar_nivel_economico,
    construir_estratos_referenciales,
)
from domain.data_loader import (
    cargar_alimentos_consumo,
    cargar_canasta_historica,
    cargar_granos_referencia,
    cargar_ingresos_regionales,
)
from ui.charts import (
    crear_grafica_canasta_historica,
    crear_grafica_comparativa_regional,
    crear_grafica_historico_alimento,
    crear_grafica_peso_alimentos,
)
from ui.components import (
    inyectar_estilos,
    renderizar_encabezado,
    renderizar_footer,
    renderizar_kpis_alimento,
    renderizar_kpis_hogar,
    renderizar_tarjeta_nse,
)

# ==============================================================================
# 1. CONFIGURACIÓN INICIAL Y ESTILOS
# ==============================================================================
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)
inyectar_estilos()

# ==============================================================================
# 2. CARGA DE DATOS Y ESTADO DE SESIÓN
# ==============================================================================
ESTRATOS = construir_estratos_referenciales()
DF_HISTORICO = cargar_canasta_historica()
DF_GRANOS = cargar_granos_referencia()
DF_REGIONAL = cargar_ingresos_regionales()
ANIOS_ALIMENTOS_NUM, ALIMENTOS_CONSUMO, META_ALIMENTOS = cargar_alimentos_consumo()

if "estrato_actual" not in st.session_state:
    st.session_state.estrato_actual = "Estrato 1 (Bajo)"
if "slider_ingreso" not in st.session_state:
    st.session_state.slider_ingreso = ESTRATOS["Estrato 1 (Bajo)"]["ingreso"]
if "slider_integrantes" not in st.session_state:
    st.session_state.slider_integrantes = HOGAR_REFERENCIA_ESTRATOS
if "privacidad_aceptada" not in st.session_state:
    st.session_state.privacidad_aceptada = False
if "alimento_seleccionado" not in st.session_state:
    st.session_state.alimento_seleccionado = next(iter(ALIMENTOS_CONSUMO.keys()))


def cb_seleccionar_estrato(nombre: str) -> None:
    """Sincroniza el estrato activo con los sliders de ingreso e integrantes."""
    st.session_state.estrato_actual = nombre
    st.session_state.slider_ingreso = ESTRATOS[nombre]["ingreso"]
    st.session_state.slider_integrantes = HOGAR_REFERENCIA_ESTRATOS


def cb_marcar_personalizado() -> None:
    """Actualiza el perfil activo a 'Personalizado' si el usuario ajusta sliders."""
    ingreso_act = st.session_state.slider_ingreso
    integ_act = st.session_state.slider_integrantes
    coincide = None
    if integ_act == HOGAR_REFERENCIA_ESTRATOS:
        for nombre, datos in ESTRATOS.items():
            if datos["ingreso"] == ingreso_act:
                coincide = nombre
                break
    st.session_state.estrato_actual = coincide if coincide else "Personalizado"


def cb_aceptar_privacidad() -> None:
    """Oculta el banner de privacidad simplificado tras confirmación."""
    st.session_state.privacidad_aceptada = True


def cb_seleccionar_alimento(nombre_al: str) -> None:
    """Selecciona el producto activo en el comparador de alimentos."""
    st.session_state.alimento_seleccionado = nombre_al


def validar_email(correo: str) -> bool:
    """Valida formato básico de dirección de correo electrónico."""
    patron = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(patron, correo.strip()))


# ==============================================================================
# 3. ENCABEZADO Y NAVEGACIÓN POR PESTAÑAS
# ==============================================================================
renderizar_encabezado(
    perfil_actual=st.session_state.estrato_actual,
    privacidad_aceptada=st.session_state.privacidad_aceptada,
    on_aceptar_privacidad=cb_aceptar_privacidad,
)

tab_simulador, tab_alimentos, tab_datos, tab_metodologia, tab_legal, tab_privacidad = st.tabs(
    [
        "🎛️ Simulador y Nivel Económico",
        "🛒 Alimentos más Consumidos",
        "🗄️ Fuentes y Datos",
        "📐 Metodología y Fórmulas",
        "⚖️ Marco Legal y Normativo",
        "🔒 Privacidad y ARCO",
    ]
)

# ------------------------------------------------------------------------------
# PESTAÑA 1: SIMULADOR INTERACTIVO + CLASIFICADOR DE NIVEL ECONÓMICO
# ------------------------------------------------------------------------------
with tab_simulador:
    st.markdown(
        '<div class="section-header">1. Selección de Estrato Socioeconómico (Hogar Base: 4 Integrantes)</div>',
        unsafe_allow_html=True,
    )

    btn_cols = st.columns(4)
    for idx, (nombre, info) in enumerate(ESTRATOS.items()):
        with btn_cols[idx]:
            activo = st.session_state.estrato_actual == nombre
            st.button(
                f"{nombre} · NSE {info['nivel_ref']}\n${info['ingreso']:,} MXN · {info['deciles']}",
                key=f"push_estrato_{idx}",
                type="primary" if activo else "secondary",
                on_click=cb_seleccionar_estrato,
                args=(nombre,),
            )

    st.markdown(
        '<div class="section-header">2. Ajuste Dinámico de Variables del Hogar</div>',
        unsafe_allow_html=True,
    )
    s_col1, s_col2, s_col3, s_col4 = st.columns(4)

    with s_col1:
        ingreso_usuario = st.slider(
            "💵 Ingreso Mensual Hogar (MXN)",
            min_value=SLIDER_INGRESO_MIN,
            max_value=SLIDER_INGRESO_MAX,
            step=SLIDER_INGRESO_STEP,
            key="slider_ingreso",
            on_change=cb_marcar_personalizado,
        )

    with s_col2:
        integrantes = st.slider(
            "👥 Integrantes del Hogar",
            min_value=SLIDER_INTEGRANTES_MIN,
            max_value=SLIDER_INTEGRANTES_MAX,
            step=1,
            key="slider_integrantes",
            on_change=cb_marcar_personalizado,
        )

    with s_col3:
        ambito = st.selectbox(
            "🏙️ Ámbito Geográfico",
            ["Urbano (Localidades ≥ 2,500 hab.)", "Rural (Localidades < 2,500 hab.)"],
        )

    with s_col4:
        inflacion_pct = st.slider(
            "📈 Choque Inflacionario (%)",
            min_value=SLIDER_INFLACION_MIN,
            max_value=SLIDER_INFLACION_MAX,
            value=0.0,
            step=SLIDER_INFLACION_STEP,
        )

    es_urbano = "Urbano" in ambito
    resultado_hogar = simular_suficiencia_hogar(
        ingreso_mensual=float(ingreso_usuario),
        integrantes=int(integrantes),
        es_urbano=es_urbano,
        inflacion_pct=float(inflacion_pct),
    )
    nse = clasificar_nivel_economico(float(ingreso_usuario), int(integrantes))

    st.markdown(
        '<div class="section-header">3. Clasificación Socioeconómica Referencial por Ingreso (No AMAI)</div>',
        unsafe_allow_html=True,
    )
    renderizar_tarjeta_nse(nse, resultado_hogar, st.session_state.estrato_actual)

    st.markdown(
        '<div class="section-header">4. Líneas de Pobreza e Índice de Cobertura</div>',
        unsafe_allow_html=True,
    )
    renderizar_kpis_hogar(resultado_hogar, st.session_state.estrato_actual)

    st.markdown(
        '<div class="section-header">5. Visualización Comparativa e Histórica</div>',
        unsafe_allow_html=True,
    )
    g1, g2 = st.columns(2)

    with g1:
        st.plotly_chart(crear_grafica_canasta_historica(DF_HISTORICO), use_container_width=True)
        st.caption(
            "Fuente: Referencia histórica medición de pobreza (pendiente validar) · Corte: 1995–2026 · "
            "Unidad: MXN nominales/persona/mes · Tipo: Referencia histórica / Estimado rural 2026."
        )

    with g2:
        st.plotly_chart(
            crear_grafica_comparativa_regional(DF_REGIONAL, float(ingreso_usuario)),
            use_container_width=True,
        )
        st.caption(
            "Fuente: Valores de referencia analíticos (pendiente validar contra ENIGH 2024) · "
            "Unidad: MXN nominales/hogar/mes · Tipo: Referencia no verificada vs. Simulado."
        )

# ------------------------------------------------------------------------------
# PESTAÑA 2: ALIMENTOS MÁS CONSUMIDOS Y PODER ADQUISITIVO VS INGRESO
# ------------------------------------------------------------------------------
with tab_alimentos:
    st.markdown(
        '<div class="section-header">1. Selección de Alimento Básico de Mayor Consumo</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        f"Análisis calibrado al ingreso configurado: **${ingreso_usuario:,.2f} MXN/mes** ({integrantes} integrante(s) · "
        f"Nivel **{nse['codigo']}**) · Escenario de choque inflacionario activo: **{inflacion_pct:+.1f}%**"
    )

    lista_alimentos = list(ALIMENTOS_CONSUMO.keys())
    cols_grid = st.columns(4)
    for idx, nombre_al in enumerate(lista_alimentos):
        with cols_grid[idx % 4]:
            st.button(
                f"{nombre_al.split(' (')[0]}\nBase 2026: ${ALIMENTOS_CONSUMO[nombre_al]['valor']:.2f} MXN",
                key=f"btn_alim_{idx}",
                type="primary" if st.session_state.alimento_seleccionado == nombre_al else "secondary",
                on_click=cb_seleccionar_alimento,
                args=(nombre_al,),
            )

    alim_actual = ALIMENTOS_CONSUMO[st.session_state.alimento_seleccionado]
    res_alimento = evaluar_alimento_hogar(
        nombre=st.session_state.alimento_seleccionado,
        datos_alimento=alim_actual,
        ingreso_mensual=float(ingreso_usuario),
        integrantes=int(integrantes),
        inflacion_pct=float(inflacion_pct),
    )

    st.markdown(
        '<div class="section-header">2. Impacto del Alimento en el Presupuesto Familiar</div>',
        unsafe_allow_html=True,
    )
    renderizar_kpis_alimento(
        res_al=res_alimento,
        consumo_persona=float(alim_actual["consumo_mensual_persona"]),
        inflacion_pct=float(inflacion_pct),
    )

    ag1, ag2 = st.columns(2)
    with ag1:
        st.plotly_chart(
            crear_grafica_historico_alimento(
                nombre_alimento=st.session_state.alimento_seleccionado,
                anios=ANIOS_ALIMENTOS_NUM,
                serie_base=alim_actual["serie"],
                inflacion_pct=float(inflacion_pct),
            ),
            use_container_width=True,
        )
        st.caption(
            f"Fuente: {alim_actual['fuente']} · Corte: {alim_actual['fecha']} (2025 sin dato) · "
            f"Unidad: MXN/{alim_actual['unidad']} · Tipo: {alim_actual['tipo']}."
        )

    with ag2:
        st.plotly_chart(
            crear_grafica_peso_alimentos(
                alimentos=ALIMENTOS_CONSUMO,
                alimento_seleccionado=st.session_state.alimento_seleccionado,
                ingreso_usuario=float(ingreso_usuario),
                integrantes=int(integrantes),
                inflacion_pct=float(inflacion_pct),
            ),
            use_container_width=True,
        )
        st.caption(
            f"Fuente: Simulación sobre consumo mensual de referencia ({integrantes} pers.) · "
            f"Corte: {META_ALIMENTOS['fecha']} · Unidad: % del ingreso mensual · Tipo: Estimado simulado."
        )

    st.markdown(
        '<div class="section-header">3. Tabla Comparativa Integral: Consumo vs. Ingreso Mensual</div>',
        unsafe_allow_html=True,
    )
    filas_tabla = []
    total_gasto_simulado = 0.0

    for k, v in ALIMENTOS_CONSUMO.items():
        eval_item = evaluar_alimento_hogar(
            nombre=k,
            datos_alimento=v,
            ingreso_mensual=float(ingreso_usuario),
            integrantes=int(integrantes),
            inflacion_pct=float(inflacion_pct),
        )
        total_gasto_simulado += eval_item.gasto_mensual_simulado

        filas_tabla.append(
            {
                "Alimento Básico": k,
                "Categoría": eval_item.categoria,
                "Precio 2018 (MXN)": f"${eval_item.precio_2018:.2f}",
                "Precio Base 2026 (MXN)": f"${eval_item.precio_base_2026:.2f}",
                "Precio Simulado (MXN)": f"${eval_item.precio_simulado:.2f}",
                "Var. 2018–26": f"{eval_item.variacion_historica_pct:+.1f}%",
                f"Consumo ({integrantes} pers.)": f"{eval_item.consumo_hogar_mes:.1f} {eval_item.unidad}",
                "Gasto Simulado (MXN)": f"${eval_item.gasto_mensual_simulado:,.2f}",
                "% Ingreso": f"{eval_item.pct_ingreso_absorbido:.2f}%",
                "Días de Ingreso": f"{eval_item.dias_ingreso_necesarios:.2f} d",
            }
        )

    total_pct_ingreso = (total_gasto_simulado / ingreso_usuario) * 100.0
    total_dias_ingreso = total_gasto_simulado / (ingreso_usuario / DIAS_MES_ESTANDAR)

    if total_gasto_simulado > ingreso_usuario:
        st.error(
            f"🚨 **Alerta de Sobregasto Alimentario:** El costo mensual simulado de estos 8 alimentos básicos "
            f"(**${total_gasto_simulado:,.2f} MXN**) supera en **${(total_gasto_simulado - ingreso_usuario):,.2f} MXN** "
            f"({total_pct_ingreso:.1f}% del ingreso) el ingreso mensual total del hogar (**${ingreso_usuario:,.2f} MXN**)."
        )

    filas_tabla.append(
        {
            "Alimento Básico": "TOTAL (8 PRODUCTOS BÁSICOS)",
            "Categoría": "Canasta Seguimiento",
            "Precio 2018 (MXN)": "—",
            "Precio Base 2026 (MXN)": "—",
            "Precio Simulado (MXN)": "—",
            "Var. 2018–26": "—",
            f"Consumo ({integrantes} pers.)": "—",
            "Gasto Simulado (MXN)": f"${total_gasto_simulado:,.2f}",
            "% Ingreso": f"{total_pct_ingreso:.2f}%",
            "Días de Ingreso": f"{total_dias_ingreso:.2f} d",
        }
    )

    st.dataframe(pd.DataFrame(filas_tabla), use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# PESTAÑA 3: FUENTES DE BASES DE DATOS Y DESCARGA
# ------------------------------------------------------------------------------
with tab_datos:
    st.markdown(
        '<div class="section-header">Catálogo de Fuentes Estadísticas de Referencia</div>',
        unsafe_allow_html=True,
    )

    f1, f2 = st.columns(2)
    with f1:
        st.markdown(
            """
            <div class="legal-card">
                <h4>1. INEGI — Encuesta Nacional de Ingresos y Gastos de los Hogares (ENIGH)</h4>
                <p><strong>Periodicidad:</strong> Bienal (levantamientos 2016, 2018, 2020, 2022, 2024; <em>no existe levantamiento en 2026</em>).<br>
                <strong>Variables de referencia:</strong> Ingreso corriente total mensual promedio por entidad federativa y estructura porcentual del gasto en alimentos (valores pendientes de validación contra tabulados oficiales 2024).</p>
            </div>
            <div class="legal-card">
                <h4>2. Medición de Pobreza y Líneas de Bienestar (LPI y LPEI)</h4>
                <p><strong>Periodicidad:</strong> Mensual (actualización conforme al INPC de INEGI).<br>
                <strong>Variables de referencia:</strong> Valor monetario per cápita en pesos nominales de la Canasta Alimentaria (LPEI) y Canasta Total (LPI) por ámbito urbano y rural.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with f2:
        st.markdown(
            """
            <div class="legal-card">
                <h4>3. Secretaría de Economía — Sistema Nacional de Información e Integración de Mercados (SNIIM)</h4>
                <p><strong>Periodicidad:</strong> Diaria / Semanal.<br>
                <strong>Variables de referencia:</strong> Cotizaciones frecuentes al mayoreo por producto individual en Centrales de Abasto estatales (actualmente la tabla inferior muestra ejemplos ilustrativos, no datos extraídos del SNIIM).</p>
            </div>
            <div class="legal-card">
                <h4>4. PROFECO (Quién es Quién en los Precios) & Escala Analítica de Ingreso</h4>
                <p><strong>Periodicidad:</strong> Semanal / Analítica.<br>
                <strong>Variables de referencia:</strong> Precios promedio al consumidor final de alimentos básicos y umbrales referenciales propios de ingreso per cápita.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="section-header">Explorador y Descarga de Conjuntos de Datos (CSV / JSON)</div>',
        unsafe_allow_html=True,
    )

    d_col1, d_col2 = st.columns(2)
    with d_col1:
        st.markdown("**Serie Histórica Canasta Alimentaria Nominal (`data/canasta_historica.csv`)**")
        st.dataframe(DF_HISTORICO, use_container_width=True, hide_index=True)
        st.download_button(
            label="⬇️ Descargar Serie Histórica (.CSV)",
            data=DF_HISTORICO.to_csv(index=False).encode("utf-8"),
            file_name="nutrimetrics_canasta_historica_2026.csv",
            mime="text/csv",
        )

    with d_col2:
        st.markdown("**Precios de referencia ilustrativos (`data/granos_referencia.csv`)**")
        st.dataframe(DF_GRANOS, use_container_width=True, hide_index=True)
        reporte_json = json.dumps(
            {
                "plataforma": "NutriMetrics MX (Proyecto Independiente)",
                "version": APP_VERSION,
                "fecha_exportacion": str(datetime.date.today()),
                "advertencia_metodologica": "Cifras de referencia en proceso de validación; no constituyen publicación oficial.",
                "simulacion_actual": {
                    "perfil_estrato": st.session_state.estrato_actual,
                    "nivel_referencial_ingreso": nse["codigo"],
                    "decil_referencia": nse["decil"],
                    "ingreso_mensual_mxn": resultado_hogar.ingreso_mensual,
                    "ingreso_per_capita_mxn": round(resultado_hogar.ingreso_per_capita, 2),
                    "integrantes": resultado_hogar.integrantes,
                    "ambito": ambito,
                    "choque_inflacionario_pct": resultado_hogar.inflacion_pct,
                    "lpei_mxn_estimado": round(resultado_hogar.lpei, 2),
                    "lpi_mxn_estimado": round(resultado_hogar.lpi, 2),
                    "indice_cobertura_pct": round(resultado_hogar.cobertura_pct, 2),
                },
            },
            indent=2,
            ensure_ascii=False,
        )
        st.download_button(
            label="⬇️ Exportar Diagnóstico y Simulación (.JSON)",
            data=reporte_json.encode("utf-8"),
            file_name="diagnostico_nutrimetrics.json",
            mime="application/json",
        )

# ------------------------------------------------------------------------------
# PESTAÑA 4: METODOLOGÍA, ECUACIONES Y GLOSARIO TÉCNICO
# ------------------------------------------------------------------------------
with tab_metodologia:
    st.markdown(
        '<div class="section-header">Modelo Matemático del Simulador y Escala Referencial</div>',
        unsafe_allow_html=True,
    )

    m1, m2 = st.columns([3, 2])
    with m1:
        st.markdown(
            """
            <div class="island-card">
                <h4 style="color:#10B981;">Formulación de Líneas de Suficiencia y Esfuerzo Presupuestario</h4>
                <p style="color:#D1D5DB; font-size:0.92rem;">
                El cálculo de suficiencia económica parte del costo normativo per cápita mensual en pesos nominales ajustado por escala del hogar, ámbito geográfico y escenario de choque inflacionario. La clasificación NSE referencial utiliza exclusivamente el ingreso corriente per cápita y no considera ámbito geográfico ni choque inflacionario:
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.latex(r"Y_{per\_capita} = \frac{Y_{mensual}}{N_{integrantes}}")
        st.latex(r"LPEI_{hogar} = C_{alim} \times \alpha_{ámbito} \times N_{integrantes} \times (1 + \pi)")
        st.latex(r"LPI_{hogar} = C_{total} \times \alpha_{ámbito} \times N_{integrantes} \times (1 + \pi)")
        st.latex(r"Días_{ingreso} = \frac{Q_{persona} \times N_{integrantes} \times P_{simulado}}{Y_{mensual} / 30}")

    with m2:
        st.markdown(
            """
            <div class="island-card">
                <h4 style="color:#10B981;">Glosario de Parámetros</h4>
                <ul style="color:#D1D5DB; font-size:0.88rem; line-height:1.7;">
                    <li><strong>Y_per_capita:</strong> Ingreso mensual por integrante; determina el nivel referencial (E hasta A/B) sin ajustar por ámbito ni inflación.</li>
                    <li><strong>C_alim ($2,561.76 MXN):</strong> Canasta alimentaria urbana base por persona (referencia).</li>
                    <li><strong>C_total ($4,985.47 MXN):</strong> Canasta alimentaria + no alimentaria urbana base por persona (referencia).</li>
                    <li><strong>α_ámbito:</strong> 1.00 Urbano / 0.741 Rural estimado uniforme.</li>
                    <li><strong>Días_ingreso:</strong> Días de ingreso familiar (mes de 30 días) necesarios para cubrir el consumo mensual del alimento seleccionado.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------------------------
# PESTAÑA 5: MARCO LEGAL Y NORMATIVO APLICABLE (MÉXICO)
# ------------------------------------------------------------------------------
with tab_legal:
    st.markdown(
        '<div class="section-header">Marco Constitucional, Leyes Federales y Normatividad de Referencia</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        f"Última revisión editorial: {FECHA_REVISION_LEGAL}. Las reformas institucionales recientes (2024–2026) se señalan explícitamente cuando requieren verificación directa en el Diario Oficial de la Federación (DOF)."
    )

    leg1, leg2 = st.columns(2)
    with leg1:
        st.markdown(
            """
            <div class="legal-card">
                <h4>📜 Constitución Política de los Estados Unidos Mexicanos (Art. 4° y Art. 26)</h4>
                <p><strong>Artículo 4°, párrafo tercero:</strong> Reconoce el derecho humano a la alimentación nutritiva, suficiente y de calidad.<br>
                <strong>Artículo 26, apartado B:</strong> Establece el Sistema Nacional de Información Estadística y Geográfica (SNIEG) a cargo del INEGI.</p>
            </div>
            <div class="legal-card">
                <h4>⚖️ Ley General de Desarrollo Social (LGDS) y Medición de Pobreza</h4>
                <p>Establece los criterios para la definición y medición multidimensional de la pobreza en México (ingreso corriente per cápita y carencias sociales).<br>
                <em>Nota de actualización institucional (NO VERIFICADO en DOF en esta sesión):</em> Tras la reforma constitucional en materia de simplificación orgánica (finales de 2024), las atribuciones de medición de pobreza asignadas originalmente al CONEVAL fueron transferidas al INEGI; pendiente verificar la legislación secundaria vigente al corte 2026.</p>
            </div>
            <div class="legal-card">
                <h4>🌾 Ley General de la Alimentación Adecuada y Sostenible</h4>
                <p>Ordenamiento reglamentario del derecho constitucional a la alimentación publicado en el DOF en abril de 2024 (<em>nombre exacto y fecha exacta de publicación marcados como NO VERIFICADO sin consulta directa al DOF</em>).</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with leg2:
        st.markdown(
            """
            <div class="legal-card">
                <h4>📊 Ley del Sistema Nacional de Información Estadística y Geográfica (LSNIEG)</h4>
                <p>Regula la producción, difusión y conservación de la información de Interés Nacional (como la ENIGH y el INPC) producida por el INEGI.</p>
            </div>
            <div class="legal-card">
                <h4>🔓 Transparencia y Acceso a la Información Pública</h4>
                <p><em>Estatus normativo (NO VERIFICADO en DOF en esta sesión):</em> Debido a la reforma constitucional sobre órganos autónomos (extinción del INAI y redistribución de funciones de transparencia), la vigencia y denominación exacta de la Ley General de Transparencia y Acceso a la Información Pública aplicable en 2026 requiere verificación directa en el DOF.</p>
            </div>
            <div class="legal-card">
                <h4>🏷️ Etiquetado de Alimentos y Bebidas Preenvasados (NOM-051)</h4>
                <p>La norma original <code>NOM-051-SCFI/SSA1-2010</code> fue objeto de una modificación sustancial publicada en el DOF el 27 de marzo de 2020 (sistema de etiquetado frontal de advertencia). <em>Vigencia y posibles actualizaciones posteriores a 2025: NO VERIFICADO.</em></p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------------------------
# PESTAÑA 6: DECLARACIONES DE PRIVACIDAD, DERECHOS ARCO Y CANAL DE CONTACTO
# ------------------------------------------------------------------------------
with tab_privacidad:
    st.markdown(
        '<div class="section-header">Declaración de Privacidad, Arquitectura de Sesión y Contacto ARCO</div>',
        unsafe_allow_html=True,
    )

    p1, p2 = st.columns([3, 2])
    with p1:
        st.markdown(
            """
            <div class="island-card">
                <h4 style="color:#10B981;">1. Marco Normativo de Protección de Datos Personales</h4>
                <p style="color:#D1D5DB; font-size:0.88rem;">
                <strong>NutriMetrics MX</strong> es una iniciativa privada e independiente (no gubernamental). Por su naturaleza particular, le resulta aplicable la <strong>Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP)</strong> —y no la Ley General de Protección de Datos Personales en Posesión de Sujetos Obligados (LGPDPPSO), la cual rige exclusivamente a entidades públicas.<br>
                <em>Nota institucional (NO VERIFICADO):</em> Tras la extinción del INAI, la autoridad garante en materia de protección de datos de particulares pasó al ámbito del Ejecutivo Federal (Secretaría Anticorrupción y Buen Gobierno); verificar autoridad específica vigente en el DOF.
                </p>
                <h4 style="color:#10B981; margin-top:1rem;">2. Procesamiento en Streamlit Community Cloud</h4>
                <p style="color:#D1D5DB; font-size:0.88rem;">
                Esta aplicación se aloja y ejecuta en servidores de <strong>Streamlit Community Cloud</strong>. Los valores que usted ajusta en los controles (ingreso, número de integrantes, ámbito) viajan a dichos servidores para calcular los resultados en memoria temporal de sesión (<code>st.session_state</code>) y se eliminan automáticamente al cerrar la pestaña o expirar la sesión. <strong>NutriMetrics MX no almacena sus datos en bases de datos propias ni los transfiere a terceros.</strong>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with p2:
        st.markdown(
            f"""
            <div class="island-card">
                <h4 style="color:#10B981;">3. Canal de Contacto y Derechos ARCO</h4>
                <p style="color:#D1D5DB; font-size:0.88rem;">
                Esta plataforma web no recopila ni conserva datos personales en servidores propios. Si desea enviar una consulta metodológica o ejercer derechos de Acceso, Rectificación, Cancelación u Oposición (ARCO) respecto a comunicaciones previas, utilice el generador de correo adjunto hacia:<br>
                📧 <code>{CORREO_CONTACTO_ARCO}</code> <em>(correo de referencia del proyecto)</em><br><br>
                📄 <strong>Licencia de contenidos:</strong> Creative Commons Atribución 4.0 Internacional (CC BY 4.0).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with st.expander("✉️ Generador de Solicitud ARCO o Consulta Metodológica (vía Cliente de Correo)"):
        st.caption(
            "Este formulario no envía ni almacena datos en servidores de la aplicación; prepara un mensaje prellenado para que usted lo envíe directamente desde su aplicación de correo electrónico."
        )
        with st.form("form_contacto_mailto"):
            f_c1, f_c2 = st.columns(2)
            with f_c1:
                nombre_sol = st.text_input("Nombre o Seudónimo *")
                tipo_sol = st.selectbox(
                    "Tipo de Solicitud",
                    [
                        "Consulta Metodológica / Fuentes",
                        "Solicitud de Datos Específicos",
                        "Ejercicio de Derechos ARCO",
                        "Reporte de Incidencia Técnica",
                    ],
                )
            with f_c2:
                correo_sol = st.text_input("Correo Electrónico de Respuesta *")
                acepta_aviso = st.checkbox(
                    "He leído la Declaración de Privacidad y entiendo que el envío se realiza mediante mi propio cliente de correo."
                )
            mensaje_sol = st.text_area("Descripción de su solicitud *")
            generar_enlace = st.form_submit_button("Preparar Correo de Solicitud")

            if generar_enlace:
                errores = []
                if not nombre_sol.strip():
                    errores.append("Ingrese su nombre o seudónimo.")
                if not validar_email(correo_sol):
                    errores.append("Ingrese un correo electrónico válido (ejemplo@dominio.com).")
                if not mensaje_sol.strip():
                    errores.append("Describa el motivo de su solicitud.")
                if not acepta_aviso:
                    errores.append("Confirme la lectura de la Declaración de Privacidad.")

                if errores:
                    for err in errores:
                        st.warning(f"⚠️ {err}")
                else:
                    folio_dinamico = f"NMX-{datetime.date.today().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
                    asunto = quote(f"[{folio_dinamico}] {tipo_sol} - NutriMetrics MX")
                    cuerpo = quote(
                        f"Folio de referencia: {folio_dinamico}\n"
                        f"Fecha: {datetime.date.today().isoformat()}\n"
                        f"Solicitante: {nombre_sol.strip()}\n"
                        f"Correo de respuesta: {correo_sol.strip()}\n"
                        f"Tipo de solicitud: {tipo_sol}\n\n"
                        f"Detalle:\n{mensaje_sol.strip()}\n"
                    )
                    mailto_url = f"mailto:{CORREO_CONTACTO_ARCO}?subject={asunto}&body={cuerpo}"
                    st.success(
                        f"✅ Borrador preparado con folio de referencia **{folio_dinamico}**. Haga clic en el botón inferior para abrir su cliente de correo y enviarlo:"
                    )
                    st.markdown(
                        f'<a href="{mailto_url}" class="mailto-btn">📨 Abrir Cliente de Correo y Enviar ({folio_dinamico})</a>',
                        unsafe_allow_html=True,
                    )

# ==============================================================================
# 4. FOOTER INSTITUCIONAL
# ==============================================================================
renderizar_footer()
