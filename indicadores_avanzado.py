# -*- coding: utf-8 -*-
"""
Dashboard: Indicadores de SCH - Análisis Avanzado
Análisis comparativo, variaciones, KPIs y tendencias
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
from datetime import datetime

st.set_page_config(page_title="Indicadores SCH - Avanzado", page_icon="📈", layout="wide")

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

st.title("📈 Indicadores SCH - Análisis Avanzado")
st.markdown("Comparativas, variaciones, tendencias y KPIs")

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

# Normalizar columnas de periodo
cols = df_ind.columns.tolist()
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

# Opciones de alcance e indicador
alcance_options = df_ind['Alcance'].dropna().unique().tolist()
indicador_options = df_ind['Indicador'].dropna().unique().tolist()

# Sidebar
st.sidebar.header("🔧 Filtros")
sel_alcance = st.sidebar.selectbox('Alcance', alcance_options)
sel_indicador = st.sidebar.selectbox('Indicador Principal', indicador_options, index=0)
st.sidebar.markdown("---")

# ============================================================================
# SECCIÓN 1: TENDENCIA Y VARIACIONES
# ============================================================================

st.header("📊 Tendencia y Variaciones")

row_ind = df_ind[(df_ind['Alcance'] == sel_alcance) & (df_ind['Indicador'] == sel_indicador)]
if row_ind.empty:
    st.warning('No hay datos para la selección')
    st.stop()

row_ind = row_ind.iloc[0]
series = pd.to_numeric(row_ind[time_cols], errors='coerce')
labels = [str(c).replace('\n', ' ') for c in time_cols]

# Crear dataframe para análisis
df_trend = pd.DataFrame({
    'Periodo': labels,
    'Valor': series.values,
    'Index': range(len(labels))
})

# Gráfico de línea con área
fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(
    x=df_trend['Periodo'],
    y=df_trend['Valor'],
    fill='tozeroy',
    fillcolor='rgba(43, 108, 176, 0.2)',
    line=dict(color='#2b6cb0', width=3),
    marker=dict(size=8),
    name=sel_indicador,
    text=[f"{v:.2f}" if pd.notna(v) else 'N/A' for v in df_trend['Valor']],
    textposition='top center'
))
fig_trend.update_layout(height=450, hovermode='x unified', title=f"Evolución de {sel_indicador} ({sel_alcance})")
st.plotly_chart(fig_trend, use_container_width=True)

# ============================================================================
# SECCIÓN 2: MÉTRICAS CLAVE
# ============================================================================

st.markdown("---")
st.header("📌 Indicadores Clave")

col1, col2, col3, col4 = st.columns(4)

with col1:
    val_actual = series.dropna().iloc[-1] if len(series.dropna()) > 0 else 0
    st.metric("Valor Actual", f"{val_actual:.2f}")

with col2:
    val_anterior = series.dropna().iloc[-2] if len(series.dropna()) > 1 else 0
    if val_anterior != 0:
        var_pct = ((val_actual - val_anterior) / abs(val_anterior)) * 100
    else:
        var_pct = 0
    color = "🟢" if var_pct >= 0 else "🔴"
    st.metric(f"Variación % M/M", f"{var_pct:+.1f}%", delta=f"{color}")

with col3:
    promedio = series.dropna().mean()
    st.metric("Promedio", f"{promedio:.2f}")

with col4:
    max_val = series.dropna().max()
    min_val = series.dropna().min()
    rango = max_val - min_val
    st.metric("Rango (Max-Min)", f"{rango:.2f}")

# ============================================================================
# SECCIÓN 3: COMPARATIVA POR CATEGORÍA (TODOS LOS INDICADORES)
# ============================================================================

st.markdown("---")
st.header("🔄 Comparativa de Indicadores por Alcance")

# Obtener últimos valores de todos los indicadores para este alcance
comparison_data = []
for ind in indicador_options:
    row = df_ind[(df_ind['Alcance'] == sel_alcance) & (df_ind['Indicador'] == ind)]
    if not row.empty:
        last_val = pd.to_numeric(row.iloc[0][time_cols], errors='coerce').dropna().iloc[-1] if len(pd.to_numeric(row.iloc[0][time_cols], errors='coerce').dropna()) > 0 else None
        comparison_data.append({'Indicador': ind, 'Valor': last_val})

df_comp = pd.DataFrame(comparison_data)
df_comp = df_comp.dropna().sort_values('Valor', ascending=True)

fig_comp = go.Figure(data=[go.Bar(
    y=df_comp['Indicador'],
    x=df_comp['Valor'],
    orientation='h',
    marker=dict(color=df_comp['Valor'], colorscale='Viridis'),
    text=[f"{v:.2f}" for v in df_comp['Valor']],
    textposition='outside'
)])
fig_comp.update_layout(height=400, title=f"Últimos valores de indicadores ({sel_alcance})")
st.plotly_chart(fig_comp, use_container_width=True)

# ============================================================================
# SECCIÓN 4: MATRIZ DE HEATMAP - TODOS LOS ALCANCES
# ============================================================================

st.markdown("---")
st.header("🔥 Matriz de Desempeño (Todos los Alcances)")

# Crear matriz alcance vs indicador
matrix_data = []
for alc in alcance_options:
    row_data = {'Alcance': alc}
    for ind in indicador_options[:5]:  # Limitar a 5 indicadores por legibilidad
        row = df_ind[(df_ind['Alcance'] == alc) & (df_ind['Indicador'] == ind)]
        if not row.empty:
            last_val = pd.to_numeric(row.iloc[0][time_cols], errors='coerce').dropna().iloc[-1] if len(pd.to_numeric(row.iloc[0][time_cols], errors='coerce').dropna()) > 0 else np.nan
            row_data[ind] = last_val
    matrix_data.append(row_data)

df_matrix = pd.DataFrame(matrix_data).set_index('Alcance')

fig_heatmap = go.Figure(data=go.Heatmap(
    z=df_matrix.values,
    x=df_matrix.columns,
    y=df_matrix.index,
    colorscale='RdYlGn',
    text=[[f"{v:.2f}" if pd.notna(v) else 'N/A' for v in row] for row in df_matrix.values],
    texttemplate='%{text}',
    textfont={"size": 10},
    hovertemplate='<b>%{y}</b><br>%{x}<br>Valor: %{z:.2f}<extra></extra>'
))
fig_heatmap.update_layout(height=400, title="Matriz de Desempeño por Alcance")
st.plotly_chart(fig_heatmap, use_container_width=True)

# ============================================================================
# SECCIÓN 5: TABLA DESCARGABLE
# ============================================================================

st.markdown("---")
st.header("📋 Datos Completos")

# Tabla con todos los periodos del indicador seleccionado
export_df = pd.DataFrame({
    'Periodo': labels,
    sel_indicador: series.values,
    'Variación %': [np.nan] + [((series.iloc[i] - series.iloc[i-1]) / series.iloc[i-1] * 100) if pd.notna(series.iloc[i]) and pd.notna(series.iloc[i-1]) and series.iloc[i-1] != 0 else np.nan for i in range(1, len(series))]
})

st.dataframe(export_df, use_container_width=True)

# Descarga
csv_bytes = export_df.to_csv(index=False).encode('utf-8')
st.download_button(
    label='📥 Descargar análisis (CSV)',
    data=csv_bytes,
    file_name=f'analisis_{sel_indicador}_{sel_alcance}_{datetime.now().strftime("%Y%m%d")}.csv',
    mime='text/csv'
)

st.sidebar.markdown("---")
st.sidebar.caption(f"Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
