import requests  # Importa a biblioteca requests para fazer requisições HTTP
from dotenv import load_dotenv, find_dotenv # Importa a função load_dotenv para carregar variáveis de ambiente
import os, json  # Importa a biblioteca os para acessar variáveis de ambiente
from pydantic import TypeAdapter  # Importa o TypeAdapter do Pydantic para validação de tipos
from models.DespesaDTO import DespesaOut, DespesaCreate, DespesaUpdate  # Importa os modelos do módulo models.DespesaDTO
from typing import List, Optional  # Importa List e Optional do módulo typing para tipagem de listas
import streamlit as st  # Importa a biblioteca Streamlit para criar a interface do usuário
from helpers.jsonable import _jsonable  # Importa a função _jsonable do módulo helps.josonable para tornar objetos JSON serializáveis
from helpers.auth import get_auth_headers
import requests
from helpers.errorHelper import message_error


load_dotenv(find_dotenv())  # Carrega as variáveis de ambiente do arquivo .env

class DespesaService:
    def __init__(self, timeout=15.0):
        self.base_url = os.getenv("BASE_URL_API")  # Obtém a URL base da API a partir das variáveis de ambiente
        self.timeout = timeout  # Define o tempo limite para as requisições HTTP
        self._list_adapter = TypeAdapter(list[DespesaOut])  # Cria um TypeAdapter para validar listas de DespesaOut

    @st.cache_data(show_spinner=False, ttl=30)
    def list(_self, despesaDeHoje: Optional[bool] = None) -> List[DespesaOut]:
        url = f"{_self.base_url}/despesa/"  # Constrói a URL para listar as despesas
        params = {"despesaDeHoje": despesaDeHoje}
        if  despesaDeHoje is not None:
            params["despesaDeHoje"] = despesaDeHoje  # Adiciona o parâmetro despesaDeHoje à requisição, se fornecido
            
        r = requests.get(url, headers=get_auth_headers(), params=params, timeout=_self.timeout)  # Faz uma requisição GET para obter a lista de despesas
        r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
        return _self._list_adapter.validate_python(r.json() or [])  # Valida e retorna a lista de despesas

        
    @st.cache_data(show_spinner=False, ttl=30)
    def get(_self, id_: int) -> Optional[DespesaOut] | None:
        url = f"{_self.base_url}/despesa/{id_}"  # Constrói a URL para obter uma despesa específica
        r = requests.get(url, headers=get_auth_headers(), timeout=_self.timeout)  # Faz uma requisição GET para obter a despesa
        r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
        if r.status_code == 404:
            return None  # Retorna None se a despesa não for encontrada
        
        data = r.json()  # Obtém os dados da resposta em formato JSON
        return None if not data else DespesaOut.model_validate(data)  # Valida e retorna a despesa
        
    def create(_self, despesa: DespesaCreate) -> Optional[DespesaOut]:
        url = f"{_self.base_url}/despesa/"  # Constrói a URL para criar uma nova despesa
        payload = _jsonable(despesa.model_dump())  # Converte o modelo DespesaCreate em um formato JSON serializável
        r = requests.post(url, headers=get_auth_headers(), data=json.dumps(payload), timeout=_self.timeout)  # Faz uma requisição POST para criar a despesa
        r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
        data = r.json()  # Obtém os dados da resposta em formato JSON
        st.cache_data.clear()  # Limpa o cache para garantir que a lista de despesas seja atualizada na próxima consulta
        return None if not data else DespesaOut.model_validate(data)  # Valida e retorna a despesa criada
        
    def update(self, despesa: DespesaUpdate) -> Optional[DespesaOut] | None:
        url = f"{self.base_url}/despesa/"  # Constrói a URL para atualizar uma despesa existente
        payload = _jsonable(despesa.model_dump())  # Converte o modelo DespesaUpdate em um formato JSON serializável
        r = requests.put(url, headers=get_auth_headers(), data=json.dumps(payload), timeout=self.timeout)  # Faz uma requisição PUT para atualizar a despesa
        r.raise_for_status()  # Verifica se a resposta foi bem-sucedida (status code 200-299)
        data = r.json()  # Obtém os dados da resposta em formato JSON
        st.cache_data.clear()  # Limpa o cache para garantir que a lista de despesas seja atualizada na próxima consulta
        return None if not data else DespesaOut.model_validate(data)  # Valida e retorna a despesa criada
        
    def delete(_self, id_: int) -> None | bool:
        url = f"{_self.base_url}/despesa/{id_}"  # Constrói a URL para excluir uma despesa existente
        r = requests.delete(url, headers=get_auth_headers(), timeout=_self.timeout)  # Faz uma requisição DELETE para excluir a despesa
    
        if r.status_code not in (200, 202, 204):  # Verifica se a resposta indica sucesso (status code 200, 202 ou 204)
            return r.raise_for_status() 
        st.cache_data.clear()  # Limpa o cache para garantir que a lista de despesas seja atualizada na próxima consulta
        return True  # Retorna True se a exclusão foi bem-sucedida 