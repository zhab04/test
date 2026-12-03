import os
import hashlib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

st.set_page_config(
    page_title="Seguridad Alimentaria México 2026 | CONEVAL - INEGI - SNIIM",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = "data" if os.path.isdir("data") else "."

def fpath(name: str) -> str:
    p = os.path.join(DATA_DIR, name)
    return p if os.path.exists(p) else name

def parse_mx_num(val):
    if pd.isna(val):
        return np.nan
    s = str(val).strip().strip('"').replace("\xa0", "").replace("%", "").strip()
    if s in ["", "-", "ND", "N/D", "NA", "nan", "None"]:
        return np.nan
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    else:
        parts = s.split(".")
        if len(parts) > 2:
            s = "".join(parts[:-1]) + "." + parts[-1]
        elif len(parts) == 2 and len(parts[1]) == 3 and parts[0].isdigit():
            s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return np.nan

MESES_MAP = {
    "Enero": 1, "Febrero": 2, "Marzo": 3, "Abril": 4, "Mayo": 5, "Junio": 6,
    "Julio": 7, "Agosto": 8, "Septiembre": 9, "Octubre": 10, "Noviembre": 11, "Diciembre": 12
}

@st.cache_data
def load_lp() -> pd.DataFrame:
    with open(fpath("lp_2026(Cuadro 1).csv"), "r", encoding="latin1") as fp:
        lines = [l.strip().split(";") for l in fp]
    cur_yr, rows = None, []
    for r in lines[12:425]:
        if not r or len(r) < 7:
            continue
        yr_str = r[0].strip().replace("\xa0", "").replace(" ", "")
        if yr_str.isdigit():
            cur_yr = int(yr_str)
        mes_s = r[1].strip()
        if cur_yr is not None and mes_s in MESES_MAP:
            m_num = MESES_MAP[mes_s]
            rows.append({
                "anio": cur_yr,
                "mes": m_num,
                "periodo": f"{cur_yr}-{m_num:02d}",
                "ca_rural": parse_mx_num(r[2].replace(" ", "")),
                "ca_urbano": parse_mx_num(r[3].replace(" ", "")),
                "ct_rural": parse_mx_num(r[5].replace(" ", "")),
                "ct_urbano": parse_mx_num(r[6].replace(" ", "")),
            })
    df = pd.DataFrame(rows).dropna(subset=["ca_urbano", "ca_rural"]).reset_index(drop=True)
    df["t"] = np.arange(len(df))
    return df

@st.cache_data
def load_enigh_entidades() -> pd.DataFrame:
    with open(fpath("tablero_ingresosygastos(Resultados por entidad federati).csv"), "r", encoding="latin1") as fp:
        lines = [l.strip().split(";") for l in fp]
    rows = []
    for r in lines[9:42]:
        if not r or not r[0].strip():
            continue
        y20 = parse_mx_num(r[3])
        y24 = parse_mx_num(r[5])
        rows.append({
            "entidad": r[0].strip(),
            "ingreso_2020": y20,
            "ingreso_2024": y24,
            "crec_20_24_pct": ((y24 - y20) / y20 * 100) if y20 and y20 > 0 else np.nan,
        })
    return pd.DataFrame(rows)

@st.cache_data
def load_coneval_data():
    ch = pd.read_csv(
        fpath("concentradohogar.csv"),
        usecols=["folioviv", "foliohog", "est_socio", "tam_loc", "tot_integ", "ing_cor", "gasto_mon", "alimentos", "factor"],
    )
    ch = ch[(ch["ing_cor"] > 0) & (ch["gasto_mon"] > 0)].copy()
    ch["ing_mensual"] = ch["ing_cor"] / 3.0
    ch["alim_mensual"] = ch["alimentos"] / 3.0
    ch["pct_alim_gasto"] = np.clip((ch["alimentos"] / ch["gasto_mon"]) * 100, 0, 100)
    gh_path = fpath("gastoshogar_sintetico_coneval.csv")
    gh = pd.read_csv(gh_path) if os.path.exists(gh_path) else pd.DataFrame()
    return ch, gh

@st.cache_data
def load_sniim_and_qqp():
    sniim_dfs = []
    for fname, cat in [
        ("PRUSEMANAL 02122026(Comparativo de GB).csv", "Granos Básicos (SNIIM)"),
        ("02(12)2026COMPARTPdiariosDFJalyNL(Comparativo de f y h).csv", "Frutas y Hortalizas (SNIIM)"),
    ]:
        p = fpath(fname)
        if os.path.exists(p):
            try:
                d = pd.read_csv(p, sep=";", encoding="latin1", on_bad_lines="skip")
                d["fuente_sniim"] = cat
                sniim_dfs.append(d)
            except Exception:
                pass
    qqp_p = fpath("qqp_canasta_basica_sintetico_2026.csv")
    qqp = pd.read_csv(qqp_p) if os.path.exists(qqp_p) else pd.DataFrame()
    return sniim_dfs, qqp

st.sidebar.title("Navegación del Proyecto")
st.sidebar.markdown("**Alumno:** Villegas Aguilar David Abdiel  \n**Matrícula:** `261120308`")
vista = st.sidebar.radio(
    "Selecciona módulo:",
    [
        "1. Panorama Ejecutivo (2026)",
        "2. Líneas de Pobreza y Regresión",
        "3. ENIGH 2024 y Clustering K-Means",
        "4. Microdatos CONEVAL (Ley de Engel)",
        "5. Precios SNIIM y PROFECO QQP",
        "6. Gobernanza y SHA-256",
    ],
)

df_lp = load_lp()
df_ef = load_enigh_entidades()
df_ch, df_gh = load_coneval_data()
sniim_list, df_qqp = load_sniim_and_qqp()

if vista == "1. Panorama Ejecutivo (2026)":
    st.title("Inteligencia Alimentaria y Seguridad Nutricional en México")
    st.caption("Integración Multi-Fuente: CONEVAL • INEGI ENIGH 2024 • Líneas de Pobreza 1992–Oct 2026 • SNIIM • PROFECO QQP")

    ult = df_lp.iloc[-1]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Canasta Alimentaria Urbana (Oct 2026)", f"${ult['ca_urbano']:,.2f} MXN", "+10.04 MXN/mes")
    c2.metric("Canasta Alimentaria Rural (Oct 2026)", f"${ult['ca_rural']:,.2f} MXN", "+6.49 MXN/mes")
    c3.metric("Ingreso Mensual Nacional (ENIGH 2024)", "$25,955 MXN", "Brecha 2.85x NL vs Chiapas")
    c4.metric("Hogares en Muestra Activa (CONEVAL)", f"{len(df_ch):,}", "4 estratos socioeconómicos")

    st.subheader("Simulador de Suficiencia Alimentaria del Hogar")
    col_a, col_b = st.columns(2)
    integrantes = col_a.slider("Número de integrantes en el hogar:", 1, 10, 4)
    ambito = col_b.selectbox("Ámbito geográfico:", ["Urbano (>= 2,500 hab.)", "Rural (< 2,500 hab.)"])
    costo_ca = (ult["ca_urbano"] if "Urbano" in ambito else ult["ca_rural"]) * integrantes
    costo_ct = (ult["ct_urbano"] if "Urbano" in ambito else ult["ct_rural"]) * integrantes
    st.info(
        f"Para un hogar de **{integrantes} integrantes** en ámbito **{ambito.split()[0]}**, "
        f"la **Línea de Pobreza Extrema (solo alimentos)** exige **${costo_ca:,.2f} MXN/mes**, "
        f"y la **Línea de Pobreza por Ingresos (total)** asciende a **${costo_ct:,.2f} MXN/mes**."
    )

elif vista == "2. Líneas de Pobreza y Regresión":
    st.title("Evolución Histórica y Regresión Lineal de las Líneas de Pobreza")
    anio_ini = st.slider("Año inicial de visualización:", 1993, 2024, 2018)
    sub = df_lp[df_lp["anio"] >= anio_ini].copy()
    fig = px.line(
        sub,
        x="periodo",
        y=["ca_urbano", "ca_rural", "ct_urbano", "ct_rural"],
        labels={"value": "MXN por persona/mes", "periodo": "Periodo", "variable": "Indicador"},
        title="Evolución Mensual de las Líneas de Pobreza (INEGI-CONEVAL)",
    )
    st.plotly_chart(fig, use_container_width=True)

    rec = df_lp[df_lp["anio"] >= 2023].copy().reset_index(drop=True)
    rec["t_rec"] = np.arange(len(rec))
    lr = LinearRegression().fit(rec[["t_rec"]], rec["ca_urbano"])
    pred = lr.predict(rec[["t_rec"]])
    st.success(
        f"**Modelo Lineal Urbano (2023–Oct 2026):** Pendiente = **+${lr.coef_[0]:.2f} MXN/mes** | "
        f"$R^2$ = **{r2_score(rec['ca_urbano'], pred):.4f}** | RMSE = **${np.sqrt(mean_squared_error(rec['ca_urbano'], pred)):.2f} MXN**"
    )

elif vista == "3. ENIGH 2024 y Clustering K-Means":
    st.title("Segmentación Territorial del Ingreso por Hogar (ENIGH 2024)")
    df_st = df_ef[df_ef["entidad"] != "Nacional"].dropna().copy()
    k = st.slider("Número de clústeres (K):", 2, 5, 3)
    X = StandardScaler().fit_transform(df_st[["ingreso_2024", "crec_20_24_pct"]])
    df_st["Cluster"] = KMeans(n_clusters=k, random_state=42, n_init=10).fit_predict(X).astype(str)

    fig = px.scatter(
        df_st,
        x="ingreso_2024",
        y="crec_20_24_pct",
        color="Cluster",
        text="entidad",
        labels={"ingreso_2024": "Ingreso Mensual 2024 (MXN)", "crec_20_24_pct": "Variación Real 2020–2024 (%)"},
        title=f"Clustering K-Means (K={k}) de las 32 Entidades Federativas",
    )
    fig.update_traces(textposition="top center")
    st.plotly_chart(fig, use_container_width=True)

    if k >= 2:
        c_counts = df_st["Cluster"].value_counts()
        top2 = c_counts.index[:2].tolist()
        g0 = df_st[df_st["Cluster"] == top2[0]]["ingreso_2024"]
        g1 = df_st[df_st["Cluster"] == top2[1]]["ingreso_2024"]
        if len(g0) > 1 and len(g1) > 1:
            u_stat, p_val = stats.mannwhitneyu(g0, g1)
            st.write(f"**Prueba U de Mann-Whitney (Clúster {top2[0]} vs Clúster {top2[1]}):** $U = {u_stat:.2f}$, $p = {p_val:.4e}$")

elif vista == "4. Microdatos CONEVAL (Ley de Engel)":
    st.title("Análisis de Microdatos CONEVAL y Ley de Engel")
    res_socio = (
        df_ch.groupby("est_socio", as_index=False)
        .agg(
            hogares=("folioviv", "count"),
            ingreso_mensual_prom=("ing_mensual", "mean"),
            gasto_alim_mensual_prom=("alim_mensual", "mean"),
            pct_gasto_en_alimentos=("pct_alim_gasto", "mean"),
        )
    )
    res_socio["Estrato"] = res_socio["est_socio"].map({1: "1 - Bajo", 2: "2 - Medio-Bajo", 3: "3 - Medio-Alto", 4: "4 - Alto"})
    fig = px.bar(
        res_socio,
        x="Estrato",
        y="pct_gasto_en_alimentos",
        color="Estrato",
        text_auto=".1f",
        title="Porcentaje del Gasto Monetario Destinado a Alimentos por Estrato Socioeconómico",
        labels={"pct_gasto_en_alimentos": "% del Gasto Monetario"},
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(res_socio[["Estrato", "hogares", "ingreso_mensual_prom", "gasto_alim_mensual_prom", "pct_gasto_en_alimentos"]].round(2), use_container_width=True)

    if not df_gh.empty:
        st.subheader("Desglose de Rubros Alimentarios (Dataset Sintético Calibrado CONEVAL)")
        rubros = df_gh.groupby("descripcion_rubro", as_index=False)["gasto_mensual_est"].mean().sort_values("gasto_mensual_est", ascending=False)
        fig2 = px.bar(rubros, x="gasto_mensual_est", y="descripcion_rubro", orientation="h", title="Gasto Mensual Promedio por Rubro (MXN)")
        st.plotly_chart(fig2, use_container_width=True)

elif vista == "5. Precios SNIIM y PROFECO QQP":
    st.title("Cotizaciones Mayoristas (SNIIM) y Monitoreo Minorista (PROFECO QQP)")
    if not df_qqp.empty:
        st.subheader("Precios Minoristas Calibrados PROFECO QQP (2026)")
        num_cols = df_qqp.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = [c for c in df_qqp.columns if c not in num_cols and c != "es_sintetico"]
        if cat_cols and num_cols:
            grp_col = st.selectbox("Agrupar precios QQP por:", cat_cols)
            val_col = num_cols[0]
            agg_qqp = df_qqp.groupby(grp_col, as_index=False)[val_col].mean().sort_values(val_col, ascending=False).head(15)
            fig_q = px.bar(agg_qqp, x=grp_col, y=val_col, title=f"Promedio de {val_col} por {grp_col}")
            st.plotly_chart(fig_q, use_container_width=True)
        st.dataframe(df_qqp.head(40), use_container_width=True)
    for d_sn in sniim_list:
        st.subheader(d_sn["fuente_sniim"].iloc[0])
        st.dataframe(d_sn.head(30), use_container_width=True)

elif vista == "6. Gobernanza y SHA-256":
    st.title("Auditoría de Integridad SHA-256 y Cumplimiento Normativo")
    st.markdown(
        """
        - **LFPDPPP:** Microdatos anonimizados mediante llaves estadísticas (`folioviv`, `foliohog`), sin PII.
        - **Transparencia Metodológica:** Los archivos sintéticos (`poblacion_sintetico_coneval.csv`, `gastoshogar_sintetico_coneval.csv`, `qqp_canasta_basica_sintetico_2026.csv`) incluyen la bandera `es_sintetico = True`.
        """
    )
    hashes = []
    for fname in sorted(os.listdir(DATA_DIR)):
        p = os.path.join(DATA_DIR, fname)
        if os.path.isfile(p):
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            hashes.append({"Archivo": fname, "SHA-256": h})
    st.table(pd.DataFrame(hashes))
