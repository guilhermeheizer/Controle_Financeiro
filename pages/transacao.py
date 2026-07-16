import streamlit as st
import pandas as pd
from datetime import datetime
from _services.DespesaService import DespesaService
from _services.CategoriaService import CategoriaService
from _services.TransacaoService import TransacaoService
from models.TransacaoDTO import TransacaoCreate, TransacaoUpdate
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
_transacaoService = TransacaoService()

st.set_page_config(
    page_title="Despesas",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Transações")
st.caption("Gerencie as transações financeiras. Adicione, edite ou exclua transações para organizar melhor suas finanças.")

# Instanciando as variaveis numa lista vazia porque se não fizer isto as variaveis não são reconehecidas 
categorias = []
despesas = []
rows = []

try:
    categorias = [(x.id, x.Descricao) for x in _categoriaService.list()]
    despesas = [(x.id, x.Descricao) for x in _despesaService.list()]
    rows = [x.model_dump() for x in _transacaoService.list()] # Acessar o método list() do serviço de despesas para obter os dados
except ValidationError as e: # Erro da validação da models em usuarioDTO.py
    for err in e.errors():
        st.error(err["msg"])
except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
    msg = message_error(e)
    st.error(msg)
except Exception as e:
    st.error(f"Ocorreu um erro inesperado: {str(e)}")

transacoesDF = pd.DataFrame(rows)

edited = st.dataframe(
    transacoesDF,
    key="transacoes",
    on_select="rerun",
    selection_mode=["single-row"],
    column_config={
        "id": st.column_config.NumberColumn("ID", disabled=True),
        "IdCategoria": st.column_config.TextColumn("Categoria", disabled=True),
        "IdDespesa": st.column_config.TextColumn("Despesa", disabled=True),
        "Descricao": st.column_config.TextColumn("Descrição", disabled=True),
        "Valor": st.column_config.NumberColumn("Valor", disabled=True),
        "DataTransacao": st.column_config.TextColumn("Data da Transação", disabled=True),
        "CategoriaDescricao": st.column_config.TextColumn("Categoria", disabled=True),
        "DespesaDescricao": st.column_config.TextColumn("Despesa", disabled=True),
    },
    column_order=["Descricao", "CategoriaDescricao", "DespesaDescricao", "Valor"], # Definir a ordem das colunas
    hide_index=True
)

selecionados = transacoesDF.iloc[edited.get("selection", {}).get("rows", [])]

col1, col2, col3 = st.columns(3, gap="small")
with col1:
    add_clicked = st.button(" ➕ Incluir", type="primary", use_container_width=True, disabled=not selecionados.empty)
with col2:
    edit_clicked = st.button("✏️ Alterar", use_container_width=True, disabled=len(selecionados) != 1)
with col3:
    delete_clicked = st.button("🗑️ Excluir", use_container_width=True, disabled=selecionados.empty)


@st.dialog("Incluir Transação", width="small")
def add_dialog():
    isDespesa = st.toggle("É uma despesa?", value=False)
    idCategoria = 0
    idDespesa = 0

    with st.form("add_form", clear_on_submit=False):
        opcoesCategoria = {descricao: id for id, descricao in categorias}
        opcoesDespesa = {descricao: id for id, descricao in despesas}

        if not isDespesa:
            idCategoriaSelecionada = st.selectbox(
                "Categoria", 
                options=list(opcoesCategoria.keys()))
            idCategoria = opcoesCategoria.get(idCategoriaSelecionada, 0) if idCategoriaSelecionada else 0
        else:
            idDespesaSelecionada = st.selectbox(
                "Despesa", 
                options=list(opcoesDespesa.keys()))
            idDespesa = opcoesDespesa.get(idDespesaSelecionada, 0) if idDespesaSelecionada else 0

        descricao = st.text_input("Descrição")
        valor = st.number_input("Valor", min_value=0.01, value=float(0.01), step=0.01, format="%.2f")

        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        if submitted:
            try:
                # incluir no banco de dados
                transacao_inc = TransacaoCreate(IdCategoria=idCategoria if idCategoria != 0 else None, IdDespesa=idDespesa if idDespesa != 0 else None, Descricao=(descricao or ""), Valor=valor)
                create_transacao(transacao_inc) # Chama a função de criação e captura o erro, se houver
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


@st.dialog("Alterar Transação", width="small")
def edit_dialog():
    if selecionados.empty:
        return
    
    isDespesa = st.toggle("É uma despesa?", value=False)
    idCategoria = 0
    idDespesa = 0

    with st.form("edit_form", clear_on_submit=False):

        # selecionar categoria e despesa do banco de dados
        idsCategoria = [id_ for id_, _ in categorias]
        desc_map = dict(categorias)

        default_id_categoria = 0

        valor_categoria = selecionados.iloc[0]["IdCategoria"]

        if pd.notna(valor_categoria):
            default_id_categoria = int(valor_categoria)

        index_default_categoria = idsCategoria.index(default_id_categoria) if default_id_categoria in idsCategoria else 0

        if not isDespesa:
            idCategoriaSelecionada = st.selectbox(
                "Categoria", 
                options=idsCategoria, 
                index=index_default_categoria, 
                format_func=lambda id_: desc_map[id_]
            )
            idCategoria = int(idCategoriaSelecionada) if idCategoriaSelecionada else idsCategoria[0]

        # selecionar despesa do banco de dados
        idsDespesa = [id_ for id_, _ in despesas]
        desc_map = dict(despesas)

        default_id_despesa = 0

        valor_despesa = selecionados.iloc[0]["IdDespesa"]

        if pd.notna(valor_despesa):
            default_id_despesa = int(valor_despesa)

        index_default_despesa = idsDespesa.index(default_id_despesa) if default_id_despesa in idsDespesa else 0

        if isDespesa:
            idDespesaSelecionada = st.selectbox(
                "Despesa", 
                options=idsDespesa, 
                index=index_default_despesa, 
                format_func=lambda id_: desc_map[id_]
            )
            idDespesa = int(idDespesaSelecionada) if idDespesaSelecionada else idsDespesa[0]

        id = selecionados.iloc[0]["id"]
        descricao = st.text_input("Descrição", value=selecionados.iloc[0]["Descricao"])
        valor = st.number_input("Valor", min_value=float(0.01), value=float(selecionados.iloc[0]["Valor"]), step=float(0.01), format="%.2f")

        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        
        if submitted:
            try:
                transacao_upd = TransacaoUpdate(id=id, IdCategoria=idCategoria if idCategoria != 0 else None, IdDespesa=idDespesa if idDespesa != 0 else None, Descricao=(descricao or ""), Valor=valor)
                update_transacao(transacao_upd) # Chama a função de atualização e captura o erro, se houver
                st.session_state["toast"] = {
                    "message": "Transação alterada com sucesso",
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

@st.dialog("Excluir Transação", width="small")
def del_dialog():
    st.write("Tem certeza que deseja excluir as transações selecionadas?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Sim", use_container_width=True, type="primary"):
            try:
                delete_transacao(int(selecionados["id"].iloc[0])) # Chama a função de exclusão e captura o erro, se houver
                st.session_state["toast"] = {
                    "message": "Transação excluída com sucesso",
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


def create_transacao(transacao: TransacaoCreate):
    result = _transacaoService.create(transacao)
    return result

def update_transacao(transacao: TransacaoUpdate):
    result = _transacaoService.update(transacao)
    return result

def delete_transacao(id: int):
    result = _transacaoService.delete(id)
    return result  