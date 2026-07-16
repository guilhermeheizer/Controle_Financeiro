import streamlit as st
import pandas as pd
from datetime import datetime
from _services.DespesaService import DespesaService
from _services.CategoriaService import CategoriaService
from models.DespesaDTO import DespesaCreate, DespesaUpdate
from requests import HTTPError, RequestException
from pydantic import ValidationError
from types import SimpleNamespace
from guards.auth_guard import auth_guard
import requests
from pydantic import ValidationError
from helpers.errorHelper import message_error

auth_guard()

# Este trecho de código tem o objetivo de mostrar, por exemplo, a mensagem na inclusão "message": "Transação incluída com sucesso".
# porque ao realizar a inclusão com sucesso, colocar a mensagem em session_state e executar o comando "st.rerun()". 
# Este comando recarrega a página e como a variável "toast" esta carregar, então vai aparecer no canto superior direito a mensagem
toast = st.session_state.pop("toast", None)
if toast:
    st.toast(toast["message"], icon=toast["icon"])

_despesaService = DespesaService()
_categoriaService = CategoriaService()

st.set_page_config(
    page_title="Despesas",
    page_icon="💵",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.title("Despesas Mensais")
st.caption("Gerencie as despesas de suas transações financeiras. Adicione, edite ou exclua despesas para organizar melhor suas finanças.")

categorias = []
rows = []

despesaDeHoje = st.toggle("Despesas de hoje", value=False)

try:
    categorias = [(x.id, x.Descricao) for x in _categoriaService.list(2)] # Passando paramentro de categoria de saidas = 2
    rows = [x.model_dump() for x in _despesaService.list(despesaDeHoje)] # Acessar o método list() do serviço de despesas para obter os dados
except ValidationError as e: # Erro da validação da models em usuarioDTO.py
    for err in e.errors():
        st.error(err["msg"])
except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
    msg = message_error(e)
    st.error(msg)
except Exception as e:
    st.error(f"Ocorreu um erro inesperado: {str(e)}")

despesasDF = pd.DataFrame(rows)

edited = st.dataframe(
    despesasDF,
    key="despesas",
    on_select="rerun",
    selection_mode=["single-row"],
    column_config={
        "id": st.column_config.NumberColumn("ID", disabled=True),
        "Descricao": st.column_config.TextColumn("Descrição", disabled=True),
        "CategoriaDescricao": st.column_config.TextColumn("Categoria", disabled=True),
        "DiaCobranca": st.column_config.NumberColumn("Dia da Cobrança", disabled=True),
        "Valor": st.column_config.NumberColumn("Valor", disabled=True),
    },
    column_order=["Descricao", "CategoriaDescricao", "DiaCobranca", "Valor"], # Definir a ordem das colunas
    hide_index=True
)

selecionados = despesasDF.iloc[edited.get("selection", {}).get("rows", [])]

col1, col2, col3 = st.columns(3, gap="small")
with col1:
    add_clicked = st.button(" ➕ Incluir", type="primary", use_container_width=True, disabled=not selecionados.empty)
with col2:
    edit_clicked = st.button("✏️ Alterar", use_container_width=True, disabled=len(selecionados) != 1)
with col3:
    delete_clicked = st.button("🗑️ Excluir", use_container_width=True, disabled=selecionados.empty)


@st.dialog("Incluir Desepesa", width="small")
def add_dialog():
    with st.form("add_form", clear_on_submit=False):
        opcoes = {descricao: id for id, descricao in categorias}

        idCategoriaSelecionado = st.selectbox(
            "Categoria",
            options=list(opcoes.keys()))
        idCategoria = opcoes[idCategoriaSelecionado]

        descricao = st.text_input("Descrição")
        diaCobranca = st.number_input("Dia de Cobrança", min_value=1, max_value=31, value=1)
        valor = st.number_input("Valor", min_value=0.01, value=float(0.01), step=0.01, format="%.2f")


        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        if submitted:
            # incluir no banco de dados
            try:
                cc = DespesaCreate(IdCategoria=idCategoria, Descricao=(descricao or ""), DiaCobranca=diaCobranca, Valor=valor)
                create_despesa(cc) # Chama a função de criação e captura o erro, se houver
                st.session_state["toast"] = {
                    "message": "Despesa incluída com sucesso",
                    "icon": "✅"
                }
                st.rerun()
            except ValidationError as e: # Erro da validação da models em usuarioDTO.py
                for err in e.errors():
                    st.toast(err["msg"], icon="🚨")
                st.stop()
            except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
                msg = message_error(e)
                st.toast(msg, icon="🚨")
                st.stop()
            except Exception as e:
                st.toast(f"Ocorreu um erro inesperado: {str(e)}", icon="🚨")
                st.stop()


@st.dialog("Alterar Desepesa", width="small")
def edit_dialog():
    if selecionados.empty:
        return

    with st.form("edit_form", clear_on_submit=False):
        ids = [id_ for id_, _ in categorias]
        desc_map = dict(categorias)

        default_id = int(selecionados.iloc[0]["IdCategoria"])
        index_default = ids.index(default_id) if default_id in ids else 0

        idCategoriaSelecionada = st.selectbox(
            "Categoria", 
            options=ids, 
            index=index_default, 
            format_func=lambda id_: desc_map[id_]
        )
        idCategoria = int(idCategoriaSelecionada) if idCategoriaSelecionada else ids[0]

        id = selecionados.iloc[0]["id"]
        descricao = st.text_input("Descrição", value=selecionados.iloc[0]["Descricao"])
        diaCobranca = st.number_input("Dia de Cobrança", min_value=1, max_value=31, value=selecionados.iloc[0]["DiaCobranca"])
        valor = st.number_input("Valor", min_value=float(0.01), step=float(0.01), format="%.2f", value=float(selecionados.iloc[0]["Valor"]))

        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        
        if submitted:
            try:
                cc = DespesaUpdate(id=id, IdCategoria=idCategoria, Descricao=(descricao or ""), DiaCobranca=diaCobranca, Valor=valor)
                update_despesa(cc) # Chama a função de criação e captura o erro, se houver
                st.session_state["toast"] = {
                    "message": "Despesa alterada com sucesso",
                    "icon": "✅"
                }
                st.rerun()
            except ValidationError as e: # Erro da validação da models em usuarioDTO.py
                for err in e.errors():
                    st.toast(err["msg"], icon="🚨")
                st.stop()
            except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
                msg = message_error(e)
                st.toast(msg, icon="🚨")
                st.stop()
            except Exception as e:
                st.toast(f"Ocorreu um erro inesperado: {str(e)}", icon="🚨")
                st.stop()

@st.dialog("Excluir Desepesa", width="small")
def del_dialog():
    st.write("Tem certeza que deseja excluir as despesas selecionadas?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Sim", use_container_width=True, type="primary"):
            try:
                delete_despesa(int(selecionados["id"].iloc[0])) # Chama a função de exclusão e captura o erro, se houver
                st.session_state["toast"] = {
                    "message": "Despesa excluída com sucesso",
                    "icon": "✅"
                }
                st.rerun()
            except ValidationError as e: # Erro da validação da models em usuarioDTO.py
                for err in e.errors():
                    st.toast(err["msg"], icon="🚨")
                st.stop()
            except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
                msg = message_error(e)
                st.toast(msg, icon="🚨")
                st.stop()
            except Exception as e:
                st.toast(f"Ocorreu um erro inesperado: {str(e)}", icon="🚨")
                st.stop()
    with col2:
        if st.button("Não", use_container_width=True):
            st.rerun()


if add_clicked:
    add_dialog()

if edit_clicked:
    edit_dialog()

if delete_clicked:
    del_dialog()


def create_despesa(despesa: DespesaCreate):
    result = _despesaService.create(despesa)
    return result

def update_despesa(despesa: DespesaUpdate):
    result = _despesaService.update(despesa)
    return result

def delete_despesa(id: int):
    result = _despesaService.delete(id)
    return result   