import requests  # Importa a biblioteca requests para fazer requisições HTTP
from dotenv import load_dotenv, find_dotenv # Importa a função load_dotenv para carregar variáveis de ambiente
import os  # Importa a biblioteca os para acessar variáveis de ambiente
from pydantic import TypeAdapter  # Importa o TypeAdapter do Pydantic para validação de tipos
from models.GraficoDTO import DataJson  # Importa o modelo GraficoDTO do módulo models.GraficoDTO
from typing import List, Optional  # Importa List e Optional do módulo typing para tipagem de listas
import streamlit as st  # Importa a biblioteca Streamlit para criar a interface do usuário
from helpers.auth import get_auth_headers
from datetime import date


load_dotenv(find_dotenv())  # Carrega as variáveis de ambiente do arquivo .env

class GraficosService:
    def __init__(self, timeout=15.0):
        self.base_url = os.getenv("BASE_URL_API")  # Obtém a URL base da API a partir das variáveis de ambiente
        self.timeout = timeout  # Define o tempo limite para as requisições HTTP
         
    @st.cache_data(show_spinner=False, ttl=30)
    def get(_self,data_inicio: date, data_fim: date) -> Optional[DataJson]:
        url = f"{_self.base_url}/grafico/"  # Constrói a URL para obter um gráfico específico
        params = {}
        params["data_inicio"] = data_inicio
        params["data_fim"] = data_fim
        r = requests.get(url, headers=get_auth_headers(), params=params, timeout=_self.timeout)  # Faz uma requisição GET para obter o gráfico
        r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
        
        data = r.json()  # Obtém os dados da resposta em formato JSON
        return None if not data else DataJson.model_validate(data)  # Valida e retorna o gráfico