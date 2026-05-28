import requests  # Importa a biblioteca requests para fazer requisições HTTP
from dotenv import load_dotenv, find_dotenv # Importa a função load_dotenv para carregar variáveis de ambiente
import os, json  # Importa a biblioteca os para acessar variáveis de ambiente
from pydantic import TypeAdapter  # Importa o TypeAdapter do Pydantic para validação de tipos
from models.TransacaoDTO import TransacaoOut, TransacaoCreate, TransacaoUpdate  # Importa os modelos do módulo models.TransacaoDTO
from typing import List, Optional  # Importa List e Optional do módulo typing para tipagem de listas
import streamlit as st  # Importa a biblioteca Streamlit para criar a interface do usuário
from _services.helps.jsonable import _jsonable  # Importa a função _jsonable do módulo helps.josonable para tornar objetos JSON serializáveis


load_dotenv(find_dotenv())  # Carrega as variáveis de ambiente do arquivo .env

class TransacaoService:
    def __init__(self, timeout=15.0):
        self.base_url = os.getenv("BASE_URL_API")  # Obtém a URL base da API a partir das variáveis de ambiente
        print(f"URL base da API: {self.base_url}")  # Imprime a URL base da API para verificação
        self.timeout = timeout  # Define o tempo limite para as requisições HTTP
        self._list_adapter = TypeAdapter(list[TransacaoOut])  # Cria um TypeAdapter para validar listas de TransacaoOut

    @st.cache_data(show_spinner=False, ttl=30)
    def list(_self) -> List[TransacaoOut]:
        try:
            url = f"{_self.base_url}/transacao/"  # Constrói a URL para listar as transacoes
            r = requests.get(url, timeout=_self.timeout)  # Faz uma requisição GET para obter a lista de transacoes
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            return _self._list_adapter.validate_python(r.json() or [])  # Valida e retorna a lista de transacoes
        except requests.RequestException as e:
            print(f"Erro ao listar transacoes: {e}")  # Imprime um erro caso a requisição falhe
            return []  # Retorna uma lista vazia em caso de erro
        
    @st.cache_data(show_spinner=False, ttl=30)
    def get(_self, id_: int) -> Optional[TransacaoOut] | None:
        try:
            url = f"{_self.base_url}/transacao/{id_}"  # Constrói a URL para obter uma transacao específica
            r = requests.get(url, timeout=_self.timeout)  # Faz uma requisição GET para obter a transacao
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            if r.status_code == 404:
                return None  # Retorna None se a transacao não for encontrada
            
            data = r.json()  # Obtém os dados da resposta em formato JSON
            return None if not data else TransacaoOut.model_validate(data)  # Valida e retorna a transacao
        except requests.RequestException as e:
            print(f"Erro ao obter transacao: {e}")  # Imprime um erro caso a requisição falhe
            return None  # Retorna None em caso de erro
        
    def create(_self, transacao: TransacaoCreate) -> Optional[TransacaoOut] | None:
        try:
            url = f"{_self.base_url}/transacao/"  # Constrói a URL para criar uma nova transacao
            payload = _jsonable(transacao.model_dump())  # Converte o modelo TransacaoCreate em um formato JSON serializável
            r = requests.post(url, data=json.dumps(payload), 
                              headers={'Content-Type': 'application/json'}, timeout=_self.timeout)  # Faz uma requisição POST para criar a transacao
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            data = r.json()  # Obtém os dados da resposta em formato JSON
            st.cache_data.clear()  # Limpa o cache para garantir que a lista de transacoes seja atualizada na próxima consulta
            return None if not data else TransacaoOut.model_validate(data)  # Valida e retorna a transacao criada
        except requests.RequestException as e:
            print(f"Erro ao criar transacao: {e}")  # Imprime um erro caso a requisição falhe
            return None  # Retorna None em caso de erro 
        
    def update(_self, transacao: TransacaoUpdate) -> Optional[TransacaoOut] | None:
        try:
            url = f"{_self.base_url}/transacao/"  # Constrói a URL para atualizar uma transacao existente
            payload = _jsonable(transacao.model_dump())  # Converte o modelo TransacaoUpdate em um formato JSON serializável
            r = requests.put(url, data=json.dumps(payload), 
                              headers={'Content-Type': 'application/json'}, timeout=_self.timeout)  # Faz uma requisição PUT para atualizar a transacao
            r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
            data = r.json()  # Obtém os dados da resposta em formato JSON
            st.cache_data.clear()  # Limpa o cache para garantir que a lista de transacoes seja atualizada na próxima consulta
            return None if not data else TransacaoOut.model_validate(data)  # Valida e retorna a transacao criada
        except requests.RequestException as e:
            print(f"Erro ao atualizar transacao: {e}")  # Imprime um erro caso a requisição falhe
            return None  # Retorna None em caso de erro 
        
    def delete(_self, id_: int) -> None | bool:
        try:
            url = f"{_self.base_url}/transacao/{id_}"  # Constrói a URL para excluir uma transacao existente
            r = requests.delete(url, timeout=_self.timeout)  # Faz uma requisição DELETE para excluir a transacao
        
            if r.status_code not in (200, 202, 204):  # Verifica se a resposta indica sucesso (status code 200, 202 ou 204)
                return r.raise_for_status() 
            st.cache_data.clear()  # Limpa o cache para garantir que a lista de transacoes seja atualizada na próxima consulta
            return True  # Retorna True se a exclusão foi bem-sucedida
        except requests.RequestException as e:
            print(f"Erro ao excluir transacao: {e}")  # Imprime um erro caso a requisição falhe
            return None  # Retorna None em caso de erro   