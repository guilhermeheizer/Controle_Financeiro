import requests  # Importa a biblioteca requests para fazer requisições HTTP
from dotenv import load_dotenv, find_dotenv # Importa a função load_dotenv para carregar variáveis de ambiente
import os, json  # Importa a biblioteca os para acessar variáveis de ambiente
from pydantic import TypeAdapter  # Importa o TypeAdapter do Pydantic para validação de tipos
from models.CategoriaDTO import CategoriaOut, CategoriaCreate, CategoriaUpdate  # Importa os modelos do módulo models.CategoriaDTO
from typing import List, Optional  # Importa List e Optional do módulo typing para tipagem de listas
import streamlit as st  # Importa a biblioteca Streamlit para criar a interface do usuário
from _services.helps.jsonable import _jsonable  # Importa a função _jsonable do módulo helps.josonable para tornar objetos JSON serializáveis


load_dotenv(find_dotenv())  # Carrega as variáveis de ambiente do arquivo .env

class CategoriaService:
    def __init__(self, timeout=15.0):
        self.base_url = os.getenv("BASE_URL_API")  # Obtém a URL base da API a partir das variáveis de ambiente
        self.timeout = timeout  # Define o tempo limite para as requisições HTTP
        self._list_adapter = TypeAdapter(list[CategoriaOut])  # Cria um TypeAdapter para validar listas de CategoriaOut

    @st.cache_data(show_spinner=False, ttl=30)
    def list(_self) -> List[CategoriaOut]:
        try:
            url = f"{_self.base_url}/categoria/"  # Constrói a URL para listar as categorias
            print(f"URL para listar categorias: {url}")  # Imprime a URL para verificação
            r = requests.get(url, timeout=_self.timeout)  # Faz uma requisição GET para obter a lista de categorias
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            return _self._list_adapter.validate_python(r.json() or [])  # Valida e retorna a lista de categorias
        except requests.RequestException as e:
            print(f"Erro ao listar categorias: {e}")  # Imprime um erro caso a requisição falhe
            return []  # Retorna uma lista vazia em caso de erro
        
    @st.cache_data(show_spinner=False, ttl=30)
    def get(_self, id_: int) -> Optional[CategoriaOut] | None:
        try:
            url = f"{_self.base_url}/categoria/{id_}"  # Constrói a URL para obter uma categoria específica
            r = requests.get(url, timeout=_self.timeout)  # Faz uma requisição GET para obter a categoria
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            if r.status_code == 404:
                return None  # Retorna None se a categoria não for encontrada
            
            data = r.json()  # Obtém os dados da resposta em formato JSON
            return None if not data else CategoriaOut.model_validate(data)  # Valida e retorna a categoria
        except requests.RequestException as e:
            print(f"Erro ao obter categoria: {e}")  # Imprime um erro caso a requisição falhe
            return None  # Retorna None em caso de erro
        
    def create(self, categoria: CategoriaCreate) -> Optional[CategoriaOut] | None:
        try:
            url = f"{self.base_url}/categoria/"  # Constrói a URL para criar uma nova categoria
            payload = _jsonable(categoria.model_dump())  # Converte o modelo CategoriaCreate em um formato JSON serializável
            r = requests.post(url, data=json.dumps(payload), 
                              headers={'Content-Type': 'application/json'}, timeout=self.timeout)  # Faz uma requisição POST para criar a categoria
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            data = r.json()  # Obtém os dados da resposta em formato JSON
            st.cache_data.clear()  # Limpa o cache para garantir que a lista de categorias seja atualizada na próxima consulta
            return None if not data else CategoriaOut.model_validate(data)  # Valida e retorna a categoria criada
        except requests.RequestException as e:
            print(f"Erro ao criar categoria: {e}")  # Imprime um erro caso a requisição falhe
            return None  # Retorna None em caso de erro 
        
    def update(self, categoria: CategoriaUpdate) -> Optional[CategoriaOut] | None:
        try:
            url = f"{self.base_url}/categoria/"  # Constrói a URL para atualizar uma categoria existente
            payload = _jsonable(categoria.model_dump())  # Converte o modelo CategoriaUpdate em um formato JSON serializável
            r = requests.put(url, data=json.dumps(payload), 
                              headers={'Content-Type': 'application/json'}, timeout=self.timeout)  # Faz uma requisição PUT para atualizar a categoria
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            data = r.json()  # Obtém os dados da resposta em formato JSON
            st.cache_data.clear()  # Limpa o cache para garantir que a lista de categorias seja atualizada na próxima consulta
            return None if not data else CategoriaOut.model_validate(data)  # Valida e retorna a categoria criada
        except requests.RequestException as e:
            print(f"Erro ao atualizar categoria: {e}")  # Imprime um erro caso a requisição falhe
            return None  # Retorna None em caso de erro 
        
    def delete(self, id_: int) -> None | bool:
        try:
            url = f"{self.base_url}/categoria/{id_}"  # Constrói a URL para excluir uma categoria existente
            r = requests.delete(url, timeout=self.timeout)  # Faz uma requisição DELETE para excluir a categoria
        
            if r.status_code not in (200, 202, 204):  # Verifica se a resposta indica sucesso (status code 200, 202 ou 204)
                return r.raise_for_status() 
            st.cache_data.clear()  # Limpa o cache para garantir que a lista de categorias seja atualizada na próxima consulta
            return True  # Retorna True se a exclusão foi bem-sucedida
        except requests.RequestException as e:
            print(f"Erro ao excluir categoria: {e}")  # Imprime um erro caso a requisição falhe
            return None  # Retorna None em caso de erro   