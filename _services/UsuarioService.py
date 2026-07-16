import requests  # Importa a biblioteca requests para fazer requisições HTTP
from dotenv import load_dotenv, find_dotenv # Importa a função load_dotenv para carregar variáveis de ambiente
import os, json  # Importa a biblioteca os para acessar variáveis de ambiente
from pydantic import TypeAdapter  # Importa o TypeAdapter do Pydantic para validação de tipos
from models.UsuarioDTO import UsuarioToken, UsuarioLogin, UsuarioCreate, UsuarioOut, ExisteUsuario, UsuarioUpdatePassword  # Importa o modelo UsuarioOut do módulo models.UsuarioaDTO
from typing import Optional  # Importa List e Optional do módulo typing para tipagem de listas
import streamlit as st  # Importa a biblioteca Streamlit para criar a interface do usuário
from helpers.jsonable import _jsonable  # Importa a função _jsonable do módulo helps.josonable para tornar objetos JSON serializáveis
from helpers.auth import get_auth_headers


load_dotenv(find_dotenv())  # Carrega as variáveis de ambiente do arquivo .env

class UsuarioService:
    def __init__(self, timeout=15.0):
        self.base_url = os.getenv("BASE_URL_API")  # Obtém a URL base da API a partir das variáveis de ambiente
        self.timeout = timeout  # Define o tempo limite para as requisições HTTP
 
    def login(self, body: UsuarioLogin) -> UsuarioToken:
        url = f"{self.base_url}/usuario/login"
        payload = _jsonable(body.model_dump())
        r = requests.post(url, headers=get_auth_headers(), data=json.dumps(payload), timeout=self.timeout)  # Faz uma requisição POST para efetuar login
        r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
        st.cache_data()
        return UsuarioToken.model_validate(r.json())
        
    def register(self, body: UsuarioCreate) -> UsuarioOut:
        url = f"{self.base_url}/usuario/register"
        payload = _jsonable(body.model_dump())
        r = requests.post(url, headers=get_auth_headers(), data=json.dumps(payload), timeout=self.timeout)  # Faz uma requisição POST para registrar um novo usuário
        r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
        st.cache_data()
        return UsuarioOut.model_validate(r.json())
    
    def existe_usuario(self) -> ExisteUsuario:
        url = f"{self.base_url}/usuario/existe-usuario"
        r = requests.get(url, headers=get_auth_headers(), timeout=self.timeout)  # Faz uma requisição GET para verificar se o usuário existe
        r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
        st.cache_data()
        return ExisteUsuario.model_validate(r.json())
    
    def update_password(self, body: UsuarioUpdatePassword) -> UsuarioOut:
        url = f"{self.base_url}/usuario"
        payload = _jsonable(body.model_dump())
        r = requests.put(url, headers=get_auth_headers(), data=json.dumps(payload), timeout=self.timeout)  # Faz uma requisição PUT para atualizar a senha do usuário
        r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
        st.cache_data()
        print(f"json:{r.json()}")
        return UsuarioOut.model_validate(r.json())