import streamlit as st

pg = st.navigation([
    st.Page("pages/home.py", title="Controle Financeiro"),
    st.Page("pages/categoria.py", title="Categorias", url_path="categorias", icon="🏷️"),
    st.Page("pages/despesa.py", title="Despesas", url_path="despesas", icon="💵"),
    st.Page("pages/transacao.py", title="Transação", url_path="transacoes", icon="💸"),
    st.Page("pages/dashboard.py", title="Dashboard", url_path="dashboard", icon="📊"),
], position="top", )

pg.run()