import streamlit as st
from _services.UsuarioService import UsuarioService
from models.UsuarioDTO import UsuarioLogin, UsuarioCreate, UsuarioOut
from helpers.errorHelper import message_error
import requests
from pydantic import ValidationError
from guards.auth_guard import auth_guard



st.set_page_config(
    page_title="Novo Usuário",
    page_icon="🚪",
    layout="centered",
    initial_sidebar_state="expanded",
)

_usuarioService = UsuarioService()

try:
    existeUsuario = _usuarioService.existe_usuario()

    if existeUsuario.existeUsuario:
        claims = auth_guard()

        if "is_admin" in claims and not claims["is_admin"]:
            st.switch_page("pages/dashboard.py")

except ValidationError as e: # Erro da validação da models em usuarioDTO.py
    for err in e.errors():
        st.error(err["msg"])
except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
    msg = message_error(e)
    st.error(msg)
except Exception as e:
    st.error(f"Ocorreu um erro inesperado: {str(e)}")


st.title("Novo Usuário")

with st.form("register_form", clear_on_submit=True):  
    nomeUsuario = st.text_input("Nome do Usuário")
    email = st.text_input("E-mail")
    senha = st.text_input("Senha", type="password")

    submitted = st.form_submit_button("Cadastrar", type="primary", use_container_width=True)

    if submitted:
        try:
            body = UsuarioCreate(
                Nome=nomeUsuario,
                Email=email,
                Senha=senha
            )
            resp = _usuarioService.register(body)
            # Armazendo na sessão do login do usuário as informações do token
            st.toast("Cadastro realizado com sucesso!", icon="✅")
            
        except ValidationError as e: # Erro da validação da models em usuarioDTO.py
            for err in e.errors():
                st.error(err["msg"])
        except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
            msg = message_error(e)
            st.error(msg)
        except Exception as e:
            st.error(f"Ocorreu um erro inesperado: {str(e)}")
    