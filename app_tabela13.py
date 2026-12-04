import streamlit as st
import pandas as pd
import plotly.express as px

# Configuração da página
st.set_page_config(
    page_title="Dashboard - Meios de Transporte (Tabela 13)",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Análise de Mobilidade Urbana — Meios de Transporte")
st.markdown("Dashboard interativo desenvolvido a partir dos dados da **Tabela 13**.")

# Carregamento com cache para performance
@st.cache_data
def carregar_dados():
    df = pd.read_excel(
        'Tabela_13_Meio_de_transporte.xlsx',
        sheet_name='Exemplo gráfico Brasil',
        header=1
    )
    df = df.rename(columns={df.columns[0]: 'Meio de Transporte'})
    df = df.dropna(subset=['Meio de Transporte'])
    return df

df = carregar_dados()

# Barra lateral com filtros
st.sidebar.header("Filtros")
transportes_disponiveis = df['Meio de Transporte'].unique().tolist()
selecionados = st.sidebar.multiselect(
    "Selecione os Meios de Transporte:",
    options=transportes_disponiveis,
    default=transportes_disponiveis
)

df_filtrado = df[df['Meio de Transporte'].isin(selecionados)]

# Identifica a primeira coluna numérica para os gráficos (ajuste o nome se preferir)
colunas_numericas = df_filtrado.select_dtypes(include='number').columns.tolist()

if colunas_numericas and not df_filtrado.empty:
    coluna_valor = st.sidebar.selectbox("Métrica para análise:", colunas_numericas)

    # Métricas principais (KPIs)
    col1, col2, col3 = st.columns(3)
    total = df_filtrado[coluna_valor].sum()
    maior_cat = df_filtrado.loc[df_filtrado[coluna_valor].idxmax(), 'Meio de Transporte']
    maior_val = df_filtrado[coluna_valor].max()

    col1.metric("Total Selecionado", f"{total:,.0f}".replace(",", "."))
    col2.metric("Principal Meio de Transporte", str(maior_cat))
    col3.metric("Maior Volume Individual", f"{maior_val:,.0f}".replace(",", "."))

    st.divider()

    # Gráficos lado a lado
    graf1, graf2 = st.columns(2)

    with graf1:
        st.subheader("Comparativo por Meio de Transporte")
        fig_bar = px.bar(
            df_filtrado.sort_values(by=coluna_valor, ascending=True),
            x=coluna_valor,
            y='Meio de Transporte',
            orientation='h',
            text_auto='.2s',
            color=coluna_valor,
            color_continuous_scale='Blues'
        )
        fig_bar.update_layout(showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with graf2:
        st.subheader("Distribuição Percentual")
        fig_pie = px.pie(
            df_filtrado,
            names='Meio de Transporte',
            values=coluna_valor,
            hole=0.4
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # Tabela detalhada
    with st.expander("Visualizar Tabela de Dados Filtrada"):
        st.dataframe(df_filtrado, use_container_width=True)
else:
    st.warning("Selecione pelo menos um meio de transporte no filtro lateral.")
