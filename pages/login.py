import streamlit as st
from _services.UsuarioService import UsuarioService
from models.UsuarioDTO import UsuarioLogin, UsuarioToken, UsuarioCreate
from helpers.errorHelper import message_error
import requests
from pydantic import ValidationError
from helpers.auth_helper import AuthHelper


auth = AuthHelper()

st.set_page_config(
    page_title="Login",
    page_icon="🚪",
    layout="centered",
    initial_sidebar_state="expanded",
)
_usuarioService = UsuarioService()

st.title("Login")

with st.form("login_form", clear_on_submit=False):  
    email = st.text_input("E-mail")
    senha = st.text_input("Senha", type="password")

    submitted = st.form_submit_button("Entrar", type="primary", use_container_width=True)

    if submitted:
        try:
            body = UsuarioLogin(
                Email=email,
                Senha=senha
            )
            resp = _usuarioService.login(body)
            # Armazendo na sessão do login do usuário as informações do token
            st.session_state["access_token"] = resp.access_token
            auth.login(resp.access_token)
            st.session_state["toast"] = {
                "message": "Login realizado com sucesso!",
                "icon": "✅"
            }
            st.switch_page("pages/dashboard.py")
            
        except ValidationError as e: # Erro da validação da models em usuarioDTO.py
            for err in e.errors():
                st.error(err["msg"])
        except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
            msg = message_error(e)
            st.error(msg)
        except Exception as e:
            st.error(f"Ocorreu um erro inesperado: {str(e)}")
    