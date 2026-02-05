# -*- coding: utf-8 -*-
"""
Dashboard: Indicadores de SCH - Básico
Carga el archivo 'Indicadores regionales 25-26.xlsx' y genera gráficos combinados (barras + línea)
por cada categoría/alcance e indicador.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from io import BytesIO

st.set_page_config(page_title="Indicadores SCH - Básico", page_icon="📊", layout="wide")

# === AUTENTICACIÓN SIMPLE ===
def check_password():
    """Control de acceso con contraseña"""
    if "password_correct" not in st.session_state:
        st.session_state.password_correct = False
    
    if not st.session_state.password_correct:
        st.markdown("### 🔒 Acceso Restringido")
        pwd = st.text_input("Ingresa contraseña:", type="password", placeholder="")
        
        if pwd:
            if pwd == "indicadores2025":  # Cambia esta contraseña
                st.session_state.password_correct = True
                st.rerun()
            else:
                st.error("❌ Contraseña incorrecta")
                st.stop()
        else:
            st.info("Ingresa tu contraseña para acceder")
            st.stop()

check_password()

# === FIN AUTENTICACIÓN ===

st.title("📊 Indicadores SCH - Regionales 2025-2026")

EXCEL_PATH = r"Indicadores regionales 25-26.xlsx"

@st.cache_data
def load_indicadores(path=EXCEL_PATH):
    df = pd.read_excel(path, sheet_name='Data indicadores', header=3)
    return df

try:
    df_ind = load_indicadores()
except Exception as e:
    st.error(f"No se pudo cargar el archivo: {e}")
    st.stop()

# Normalizar nombres de columnas de periodo
cols = df_ind.columns.tolist()
# identificar inicio y fin por etiquetas conocidas
start_idx = None
end_idx = None
for i, c in enumerate(cols):
    if isinstance(c, str) and 'AC-23' in c:
        start_idx = i
    if isinstance(c, str) and 'Target 2026' in c:
        end_idx = i
if start_idx is None or end_idx is None:
    time_cols = [c for c in cols if c not in ['Unnamed: 0','Unnamed: 1','Indicador','Forma de cálculo','UM','Alcance']]
else:
    time_cols = cols[start_idx:end_idx+1]

# UI: seleccionar alcance y los indicadores para barra y línea
alcance_options = df_ind['Alcance'].dropna().unique().tolist()
indicador_options = df_ind['Indicador'].dropna().unique().tolist()

st.sidebar.header("🔧 Filtros")
sel_alcance = st.sidebar.selectbox('Alcance', alcance_options)
sel_bar = st.sidebar.selectbox('Indicador (barras)', indicador_options, index=0)
sel_line = st.sidebar.selectbox('Indicador (línea - opcional)', ['Ninguno'] + indicador_options, index=0)

st.sidebar.markdown("---")

# Buscar la fila correspondiente para cada indicador
row_bar = df_ind[(df_ind['Alcance'] == sel_alcance) & (df_ind['Indicador'] == sel_bar)]
if row_bar.empty:
    st.warning('No hay datos para el indicador de barras seleccionado')
    st.stop()
row_bar = row_bar.iloc[0]
series_bar = pd.to_numeric(row_bar[time_cols], errors='coerce')
labels = [str(c).replace('\n',' ') for c in time_cols]

series_line = None
if sel_line != 'Ninguno' and sel_line != sel_bar:
    row_line = df_ind[(df_ind['Alcance'] == sel_alcance) & (df_ind['Indicador'] == sel_line)]
    if not row_line.empty:
        series_line = pd.to_numeric(row_line.iloc[0][time_cols], errors='coerce')

# Plot combinado
fig = go.Figure()
fig.add_trace(go.Bar(
    x=labels,
    y=series_bar.values,
    name=sel_bar,
    marker=dict(color='#2b6cb0'),
    text=[f"{v:.1f}" if pd.notna(v) else '' for v in series_bar.values],
    textposition='outside'
))

if series_line is not None:
    fig.add_trace(go.Scatter(
        x=labels,
        y=series_line.values,
        name=sel_line,
        mode='lines+markers+text',
        marker=dict(color='#ef4444', size=8),
        line=dict(color='#ef4444', width=3),
        text=[f"{v:.1f}" if pd.notna(v) else '' for v in series_line.values],
        textposition='top center',
        yaxis='y2'
    ))

fig.update_layout(
    height=520,
    barmode='group',
    margin=dict(l=60, r=60, t=60, b=160),
    xaxis=dict(tickangle=-30),
    yaxis=dict(title=sel_bar),
    yaxis2=dict(title=sel_line if series_line is not None else '', overlaying='y', side='right')
)

st.plotly_chart(fig, use_container_width=True)

# Descarga
out_df = pd.DataFrame({'Periodo': labels, sel_bar: series_bar.values})
if series_line is not None:
    out_df[sel_line] = series_line.values

csv_bytes = out_df.to_csv(index=False).encode('utf-8')
st.download_button('📥 Descargar datos', data=csv_bytes, file_name=f'indicadores_{sel_alcance}.csv', mime='text/csv')

# Mostrar tabla resumida
st.markdown('---')
st.subheader('📋 Tabla de datos seleccionados')
st.dataframe(out_df.T, use_container_width=True)
