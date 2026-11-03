import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Configuración de la página
st.set_page_config(
    page_title="Dashboard de Movilidad - Subte",
    page_icon="🚇",
    layout="wide"
)

# 2. Carga optimizada de datos (para que vuele)
@st.cache_data
def cargar_datos():
    # Carga tu parquet o csv consolidado
    df = pd.read_parquet("master_dataset.parquet")
    # df["FECHA"] = pd.to_datetime(df["FECHA"])
    return df

df = cargar_datos()

# ---------------------------------------------------------
# SIDEBAR: FILTROS DINÁMICOS
# ---------------------------------------------------------
st.sidebar.header("🔍 Filtros de Búsqueda")

# Filtro 1: Rango de Fechas
fecha_min = df["FECHA"].min().date()
fecha_max = df["FECHA"].max().date()

rango_fechas = st.sidebar.date_input(
    "Selecciona Rango de Fechas",
    value=(fecha_min, fecha_max),
    min_value=fecha_min,
    max_value=fecha_max
)

# Filtro 2: Línea de Subte
lineas_disponibles = sorted(df["LINEA"].dropna().unique().tolist())
lineas_sel = st.sidebar.multiselect(
    "Líneas de Subte",
    options=lineas_disponibles,
    default=lineas_disponibles
)

# Filtro 3: Estaciones (En cascada según las líneas elegidas)
df_lineas_filtradas = df[df["LINEA"].isin(lineas_sel)]
estaciones_disponibles = sorted(df_lineas_filtradas["ESTACION"].dropna().unique().tolist())

estaciones_sel = st.sidebar.multiselect(
    "Estaciones",
    options=estaciones_disponibles,
    default=[] # Vacío = muestra todas por defecto en el filtro lógico
)

# Filtro 4: Rango Horario
horarios_disponibles = sorted(df["HORA"].unique().tolist())
hora_inicio, hora_fin = st.sidebar.select_slider(
    "Franja Horaria",
    options=horarios_disponibles,
    value=(horarios_disponibles[0], horarios_disponibles[-1])
)

# Filtro 5: Rango de Pasajeros por intervalo
max_pax = int(df["pax_TOTAL"].max())
rango_pax = st.sidebar.slider(
    "Filtrar por Volumen de Pasajeros (pax_TOTAL)",
    min_value=0,
    max_value=max_pax,
    value=(0, max_pax)
)

# ---------------------------------------------------------
# APLICACIÓN DE FILTROS AL DATAFRAME
# ---------------------------------------------------------
# Validar selección de fechas
if isinstance(rango_fechas, tuple) and len(rango_fechas) == 2:
    f_inicio, f_fin = rango_fechas
else:
    f_inicio = f_fin = rango_fechas[0]

# Máscara lógica combinada
mascara = (
    (df["FECHA"].dt.date >= f_inicio) & 
    (df["FECHA"].dt.date <= f_fin) &
    (df["LINEA"].isin(lineas_sel)) &
    (df["HORA"] >= hora_inicio) &
    (df["HORA"] <= hora_fin) &
    (df["pax_TOTAL"] >= rango_pax[0]) &
    (df["pax_TOTAL"] <= rango_pax[1])
)

# Aplicar estaciones si se seleccionaron específicas
if estaciones_sel:
    mascara = mascara & (df["ESTACION"].isin(estaciones_sel))

df_filtrado = df[mascara]

# ---------------------------------------------------------
# DASHBOARD PRINCIPAL
# ---------------------------------------------------------
st.title("📊 Panel de Análisis de Pasajeros de Subte")
st.markdown("Filtra dimensiones desde la barra lateral para explorar los datos en tiempo real.")

# KPIs o Tarjetas Principales
col1, col2, col3, col4 = st.columns(4)
col1.metric("Pasajeros Totales", f"{df_filtrado['pax_TOTAL'].sum():,}")
col2.metric("Promedio por Intervalo", f"{int(df_filtrado['pax_TOTAL'].mean() if not df_filtrado.empty else 0):,}")
col3.metric("Estaciones Evaluadas", len(df_filtrado["ESTACION"].unique()))
col4.metric("Registros Filtrados", f"{len(df_filtrado):,}")

st.divider()

# Gráfico 1: Pasajeros por Franja Horaria (Línea)
st.subheader("⏰ Flujo de Pasajeros por Franja Horaria")
df_hora = df_filtrado.groupby("HORA", as_index=False)["pax_TOTAL"].sum()
fig_hora = px.line(df_hora, x="HORA", y="pax_TOTAL", markers=True, title="Evolución Horaria")
st.plotly_chart(fig_hora, use_container_width=True)

# Gráfico 2: Top Estaciones con más Congestión
col_g1, col_g2 = st.columns(2)

with col_g1:
    st.subheader("🏆 Podio de Estaciones más Concurridas")
    df_estacion = df_filtrado.groupby("ESTACION", as_index=False)["pax_TOTAL"].sum()
    df_top_estacion = df_estacion.sort_values(by="pax_TOTAL", ascending=False).head(10)
    fig_estacion = px.bar(df_top_estacion, x="pax_TOTAL", y="ESTACION", orientation='h', title="Top 10 Estaciones")
    fig_estacion.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_estacion, use_container_width=True)

with col_g2:
    st.subheader("🚊 Distribución por Línea")
    df_linea = df_filtrado.groupby("LINEA", as_index=False)["pax_TOTAL"].sum()
    fig_linea = px.pie(df_linea, values="pax_TOTAL", names="LINEA", title="Participación por Línea", hole=0.4)
    st.plotly_chart(fig_linea, use_container_width=True)

# Vista previa de la Tabla
with st.expander("👀 Ver Tabla de Datos Filtrada"):
    st.dataframe(df_filtrado, use_container_width=True)