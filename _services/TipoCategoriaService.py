import requests  # Importa a biblioteca requests para fazer requisições HTTP
from dotenv import load_dotenv, find_dotenv # Importa a função load_dotenv para carregar variáveis de ambiente
import os  # Importa a biblioteca os para acessar variáveis de ambiente
from pydantic import TypeAdapter  # Importa o TypeAdapter do Pydantic para validação de tipos
from models.TipoCategoriaDTO import TipoCategoriaOut  # Importa o modelo TipoCategoriaOut do módulo models.TipoCategoriaDTO
from typing import List, Optional  # Importa List e Optional do módulo typing para tipagem de listas
import streamlit as st  # Importa a biblioteca Streamlit para criar a interface do usuário


load_dotenv(find_dotenv())  # Carrega as variáveis de ambiente do arquivo .env

class TipoCategoriaService:
    def __init__(self, timeout=15.0):
        self.base_url = os.getenv("BASE_URL_API")  # Obtém a URL base da API a partir das variáveis de ambiente
        self.timeout = timeout  # Define o tempo limite para as requisições HTTP
        self._list_adapter = TypeAdapter(list[TipoCategoriaOut])  # Cria um TypeAdapter para validar listas de TipoCategoriaOut
 
    @st.cache_data(show_spinner=False, ttl=30)
    def list(_self) -> List[TipoCategoriaOut]:
        try:
            url = f"{_self.base_url}/tipo-categoria"  # Constrói a URL para listar os tipos de categoria
            r = requests.get(url, timeout=_self.timeout)  # Faz uma requisição GET para obter a lista de tipos de categoria
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            return _self._list_adapter.validate_python(r.json() or [])  # Valida e retorna a lista de tipos de categoria
        except requests.RequestException as e:
            print(f"Erro ao listar tipos de categoria: {e}")  # Imprime um erro caso a requisição falhe
            return []  # Retorna uma lista vazia em caso de erro
        
    @st.cache_data(show_spinner=False, ttl=30)
    def get(_self, id_: int) -> Optional[TipoCategoriaOut] | None:
        try:
            url = f"{_self.base_url}/tipo-categoria/{id_}"  # Constrói a URL para obter um tipo de categoria específico
            r = requests.get(url, timeout=_self.timeout)  # Faz uma requisição GET para obter o tipo de categoria
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            if r.status_code == 404:
                return None  # Retorna None se o tipo de categoria não for encontrado
            
            data = r.json()  # Obtém os dados da resposta em formato JSON
            return None if not data else TipoCategoriaOut.model_validate(data)  # Valida e retorna o tipo de categoria
        except requests.RequestException as e:
            print(f"Erro ao obter tipo de categoria: {e}")  # Imprime um erro caso a requisição falhe
            return None  # Retorna None em caso de erro