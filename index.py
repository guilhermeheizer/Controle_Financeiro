import streamlit as st
from helpers.auth_helper import AuthHelper

auth = AuthHelper()

if "auth_checked" not in st.session_state:
    token = auth.get_token()

    if token:
        st.session_state["access_token"] = token
    else:
        st.session_state["access_token"] = None

    st.session_state["auth_checked"] = True

pages = [
    st.Page("pages/dashboard.py", title="Dashboard", url_path="dashboard", icon="📊"),
    #st.Page("pages/home.py", title="Controle Financeiro"),
    st.Page("pages/categoria.py", title="Categoria", url_path="categoria", icon="🏷️"),
    st.Page("pages/despesa.py", title="Despesas", url_path="despesas", icon="💵"),
    st.Page("pages/transacao.py", title="Transação", url_path="transacoes", icon="💸"),
    st.Page("pages/login.py", title="Login", url_path="login", icon="✏️"),
    st.Page("pages/register.py", title="Novo Usuário", url_path="register", icon="➕"),
    st.Page("pages/configuracoes.py", title="Configurações", url_path="configuracoes", icon="⚙️"),
]

nav = st.navigation(pages, position="sidebar")

if nav.title != "Login" and st.button("Sair", icon=":material/logout:"):
    st.session_state.clear()
    st.switch_page("pages/login.py")

nav.run()