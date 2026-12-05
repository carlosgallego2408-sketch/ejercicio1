# Dashboard automático a partir de un archivo de Excel o CSV.
# Plantilla del curso Estud-IA (sesión 8). Esta versión funciona tal como está:
# súbela primero a Streamlit y, después, reemplázala por la versión que te escriba tu IA.
# Usa solo datos ficticios: la app y el repositorio pueden ser públicos.

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dashboard automático", layout="wide")
st.title("Dashboard automático")
st.write("Sube un archivo de Excel (.xlsx) o CSV (.csv) y la app arma el tablero. Usa solo datos ficticios.")

archivo = st.file_uploader("Sube tu archivo", type=["xlsx", "csv"])

if archivo is None:
    st.info("Esperando un archivo. Puedes usar los de la carpeta datos_de_prueba del repositorio.")
    st.stop()

# 1. Leer el archivo
try:
    if archivo.name.lower().endswith(".csv"):
        datos = pd.read_csv(archivo)
    else:
        datos = pd.read_excel(archivo)
except Exception as error:
    st.error(f"No pude leer el archivo. Revisa que sea un Excel o CSV válido. Detalle: {error}")
    st.stop()

if datos.empty:
    st.warning("El archivo no tiene filas.")
    st.stop()

# 2. Indicadores generales y revisión de calidad
vacias = int(datos.isna().sum().sum())
duplicadas = int(datos.duplicated().sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Filas", len(datos))
c2.metric("Columnas", datos.shape[1])
c3.metric("Celdas vacías", vacias)
c4.metric("Filas duplicadas", duplicadas)

if vacias:
    st.warning(f"Celdas vacías: {vacias}. Revísalas antes de confiar en los totales.")
if duplicadas:
    st.warning(f"Filas repetidas: {duplicadas}. Pueden inflar los totales.")

# 3. Clasificar columnas
numericas = datos.select_dtypes(include="number").columns.tolist()
fechas = datos.select_dtypes(include="datetime").columns.tolist()
categorias = []
for col in datos.columns:
    if col in numericas or col in fechas:
        continue
    convertida = pd.to_numeric(datos[col], errors="coerce")
    if convertida.notna().mean() >= 0.8:
        # Columna que debería ser numérica, pero trae texto: se avisa y no se usa como categoría
        if convertida.isna().sum() > datos[col].isna().sum():
            st.warning(f"La columna «{col}» parece numérica, pero tiene valores de texto.")
    elif datos[col].nunique() <= 30:
        categorias.append(col)

# 4. Filtro por categoría
if categorias:
    col_filtro = st.sidebar.selectbox("Filtrar por", categorias)
    opciones = sorted(datos[col_filtro].dropna().astype(str).unique())
    elegidas = st.sidebar.multiselect("Valores", opciones, default=opciones)
    if set(elegidas) != set(opciones):  # solo filtra si quitaste algún valor
        datos = datos[datos[col_filtro].astype(str).isin(elegidas)]

# 5. Gráficos
if not numericas:
    st.info("No encontré columnas numéricas para graficar.")
else:
    valor = st.selectbox("Columna numérica", numericas, index=len(numericas) - 1)
    st.metric(f"Total de «{valor}»", f"{datos[valor].sum():,.0f}".replace(",", "."))

    if categorias:
        grupo = st.selectbox("Agrupar por", categorias)
        st.subheader(f"{valor} por {grupo}")
        st.bar_chart(datos.groupby(grupo)[valor].sum())

    if fechas:
        fecha = fechas[0]
        st.subheader(f"{valor} por mes")
        por_mes = datos.set_index(fecha)[valor].resample("MS").sum()
        por_mes.index = por_mes.index.strftime("%Y-%m")
        st.line_chart(por_mes)

# 6. Vista de los datos
st.subheader("Datos")
st.dataframe(datos)
