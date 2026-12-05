import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Configuração da página
st.set_page_config(
    page_title="Dashboard BI & Analytics - Vendas",
    page_icon="📊",
    layout="wide"
)

# Geração de base de dados simulada e consistente
@st.cache_data
def carregar_dados():
    np.random.seed(42)
    datas = pd.date_range(start="2025-01-01", end="2025-12-31", freq="D")
    n = 1200

    categorias = ["Software & SaaS", "Consultoria TI", "Cibersegurança", "Cloud & Dados", "Hardware"]
    regioes = ["Sul", "Sudeste", "Centro-Oeste", "Nordeste", "Norte"]
    canais = ["Venda Direta", "E-commerce", "Parceiros", "Inside Sales"]

    df = pd.DataFrame({
        "Data": np.random.choice(datas, n),
        "Categoria": np.random.choice(categorias, n, p=[0.30, 0.25, 0.20, 0.15, 0.10]),
        "Regiao": np.random.choice(regioes, n, p=[0.35, 0.35, 0.12, 0.12, 0.06]),
        "Canal": np.random.choice(canais, n),
        "Quantidade": np.random.randint(1, 15, n),
        "Preco_Unitario": np.random.uniform(250, 4500, n).round(2)
    })

    df["Faturamento"] = (df["Quantidade"] * df["Preco_Unitario"]).round(2)
    df["Custo"] = (df["Faturamento"] * np.random.uniform(0.45, 0.70, n)).round(2)
    df["Lucro"] = (df["Faturamento"] - df["Custo"]).round(2)
    df["Mes"] = df["Data"].dt.to_period("M").astype(str)
    return df.sort_values("Data")

df = carregar_dados()

# Barra lateral (Filtros)
st.sidebar.header("Filtros de Análise")

regioes_sel = st.sidebar.multiselect(
    "Selecione a Região:",
    options=sorted(df["Regiao"].unique()),
    default=sorted(df["Regiao"].unique())
)

categorias_sel = st.sidebar.multiselect(
    "Selecione a Categoria:",
    options=sorted(df["Categoria"].unique()),
    default=sorted(df["Categoria"].unique())
)

df_filtrado = df[
    (df["Regiao"].isin(regioes_sel)) &
    (df["Categoria"].isin(categorias_sel))
]

# Cabeçalho
st.title("📊 Dashboard de Business Intelligence & Analytics")
st.markdown("Análise interativa de performance comercial, faturamento, margem e distribuição regional.")

# KPIs Principais
total_faturamento = df_filtrado["Faturamento"].sum()
total_lucro = df_filtrado["Lucro"].sum()
margem_media = (total_lucro / total_faturamento * 100) if total_faturamento > 0 else 0
ticket_medio = df_filtrado["Faturamento"].mean() if len(df_filtrado) > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Faturamento Total", f"R$ {total_faturamento:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
col2.metric("Lucro Líquido", f"R$ {total_lucro:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
col3.metric("Margem Média", f"{margem_media:.1f}%")
col4.metric("Ticket Médio", f"R$ {ticket_medio:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

st.divider()

# Gráficos - Linha 1
graf1, graf2 = st.columns(2)

with graf1:
    st.subheader("Evolução Mensal de Faturamento e Lucro")
    df_mensal = df_filtrado.groupby("Mes")[["Faturamento", "Lucro"]].sum().reset_index()
    fig_linha = px.line(
        df_mensal,
        x="Mes",
        y=["Faturamento", "Lucro"],
        markers=True,
        labels={"value": "Valor (R$)", "Mes": "Mês", "variable": "Indicador"}
    )
    st.plotly_chart(fig_linha, use_container_width=True)

with graf2:
    st.subheader("Faturamento por Categoria")
    df_cat = df_filtrado.groupby("Categoria")["Faturamento"].sum().reset_index().sort_values("Faturamento", ascending=True)
    fig_bar = px.bar(
        df_cat,
        x="Faturamento",
        y="Categoria",
        orientation="h",
        text_auto=".2s",
        color="Faturamento",
        color_continuous_scale="Blues"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# Gráficos - Linha 2
graf3, graf4 = st.columns(2)

with graf3:
    st.subheader("Participação por Canal de Venda")
    df_canal = df_filtrado.groupby("Canal")["Faturamento"].sum().reset_index()
    fig_pizza = px.pie(
        df_canal,
        names="Canal",
        values="Faturamento",
        hole=0.4
    )
    st.plotly_chart(fig_pizza, use_container_width=True)

with graf4:
    st.subheader("Faturamento por Região")
    df_reg = df_filtrado.groupby("Regiao")["Faturamento"].sum().reset_index().sort_values("Faturamento", ascending=False)
    fig_reg = px.bar(
        df_reg,
        x="Regiao",
        y="Faturamento",
        color="Regiao",
        text_auto=".2s"
    )
    st.plotly_chart(fig_reg, use_container_width=True)

# Tabela de dados detalhados
with st.expander("Visualizar Base de Dados Filtrada"):
    st.dataframe(df_filtrado.head(100), use_container_width=True)
