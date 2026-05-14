import streamlit as st
import pandas as pd
from matplotlib import pyplot as plt

st.set_page_config(
    page_title="Dashboard",
    page_icon="📊",
    layout="centered",
    initial_sidebar_state="expanded",
)

gasto_mes ={
    "meses": ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho"],
    "gastos": [1200, 950, 1100, 1600, 1400, 1700]
}

gastos_categoria = {
    "categorias": ["Alimentação", "Transporte", "Moradia", "Lazer", "Educação"],
    "gastos": [800, 400, 1500, 6000, 700]
}

df_mes = pd.DataFrame(gasto_mes)
df_categoria = pd.DataFrame(gastos_categoria)

st.title("Dashboard Financeiro")

st.subheader("Gastos por Mês")
ano_escolhido = st.selectbox("Selecione o ano", [2024, 2025, 2026], index=0)
st.bar_chart(df_mes.set_index("meses")["gastos"],sort=False, use_container_width=True)   

st.subheader("Gastos por Categoria")

fig, ax = plt.subplots()
df_categoria.set_index("categorias").plot.pie(
    y="gastos",
    autopct="%1.1f%%",
    ax=ax,
    legend=False,
    ylabel=""
)
ax.set_ylabel("")  # remove o label lateral
st.pyplot(fig)
