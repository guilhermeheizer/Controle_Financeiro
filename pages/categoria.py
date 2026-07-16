import streamlit as st
import pandas as pd
from _services.CategoriaService import CategoriaService
from _services.TipoCategoriaService import TipoCategoriaService
from models.CategoriaDTO import CategoriaCreate, CategoriaUpdate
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

st.set_page_config(
    page_title="Categorias",
    page_icon="🏷️",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.title("Categorias")
st.caption("Gerencie as categorias de suas transações financeiras. Adicione, edite ou exclua categorias para organizar melhor suas finanças.")

_categoriaService = CategoriaService()
_tipoCategoriaService = TipoCategoriaService()

tiposcategoria = []
rows = []

try:
    tiposcategoria = [(x.id, x.Descricao) for x in _tipoCategoriaService.list()]
    rows = [x.model_dump() for x in _categoriaService.list()]
except ValidationError as e: # Erro da validação da models em usuarioDTO.py
    for err in e.errors():
        st.error(err["msg"])
except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
    msg = message_error(e)
    st.error(msg)
except Exception as e:
    st.error(f"Ocorreu um erro inesperado: {str(e)}")

categoriasDF = pd.DataFrame(rows)

edited = st.dataframe(
    categoriasDF,
    key="categorias",
    on_select="rerun",
    selection_mode=["single-row"],
    column_order=["Descricao", "TipoCategoriaDescricao"],
    column_config={
        "TipoCategoriaDescricao": st.column_config.TextColumn("Tipo de Categoria", disabled=True),
        "Descricao": st.column_config.TextColumn("Descrição", disabled=True),
    },
    hide_index=True
)

selecionados = categoriasDF.iloc[edited.get("selection", {}).get("rows", [])]

col1, col2, col3 = st.columns(3, gap="small")
with col1:
    add_clicked = st.button(" ➕ Incluir", type="primary", use_container_width=True, disabled=not selecionados.empty)
with col2:
    edit_clicked = st.button("✏️ Alterar", use_container_width=True, disabled=len(selecionados) != 1)
with col3:
    delete_clicked = st.button("🗑️ Excluir", use_container_width=True, disabled=selecionados.empty)


@st.dialog("Incluir Categoria", width="small")
def add_dialog():
    with st.form("add_form", clear_on_submit=False):
        # Selecionar do banco de dados
        opcoes = {descricao: id for id, descricao in tiposcategoria}

        idTipoCategoriaSelecionada = st.selectbox("Tipo de Categoria", options=list(opcoes.keys()))
        # idTipoCategoria = opcoes.get(idTipoCategoriaSelecionada, list(opcoes.values())[0]) if idTipoCategoriaSelecionada else list(opcoes.values())[0]
        idTipoCategoria = opcoes[idTipoCategoriaSelecionada]

        descricao = st.text_input("Descrição")
        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        if submitted:
            try:     
                cc = CategoriaCreate(IdTipoCategoria=idTipoCategoria, Descricao=(descricao or ""))
                create_categoria(cc) # Chama a função de criação e captura o erro, se houver
                st.session_state["toast"] = {
                    "message": "Categoria incluída com sucesso",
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


@st.dialog("Alterar Categoria", width="small")
def edit_dialog():
    if selecionados.empty:
        return

    with st.form("edit_form", clear_on_submit=False):

        # Trecho do vídeo, caso dê algo errado substituir por este trecho de código
        ids = [id_ for id_, _ in tiposcategoria]
        desc_map = dict(tiposcategoria)

        default_id = int(selecionados.iloc[0]["IdTipoCategoria"])
        index_default = ids.index(default_id) if default_id in ids else 0

        idTipoCategoriaSelecionado = st.selectbox("Tipo da categoria", options=ids, index=index_default)
        idTipoCategoria = int(idTipoCategoriaSelecionado) if idTipoCategoriaSelecionado is not None else ids[0]
        id = int(selecionados.iloc[0]["id"])

       #  Minha lógica
        # opcoes = {descricao: id for id, descricao in tiposcategoria}
        # opcoes_key = list(opcoes.keys())

        # default_desc = selecionados.iloc[0]["TipoCategoriaDescricao"]
        # index_deault = opcoes_key.index(default_desc) if default_desc in opcoes_key else 0

        # idTipoCategoriaSelecionado = st.selectbox("Tipo de Categoria", options=opcoes_key, index=index_deault)
        # idTipoCategoria = opcoes.get(idTipoCategoriaSelecionado, opcoes[opcoes_key[0]]) if idTipoCategoriaSelecionado else opcoes[opcoes_key[0]]
        # id = int(selecionados["id"].iloc[0])

        descricao = st.text_input("Descrição", value=selecionados.iloc[0]["Descricao"])
        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        
        if submitted:
            try:
                categoria_up = CategoriaUpdate(id=id, IdTipoCategoria=idTipoCategoria, Descricao=(descricao or "")) # Cria um objeto CategoriaUpdate com os dados do formulário
                update_categoria(categoria_up) # Chama a função de atualização e captura o erro, se houver
                st.session_state["toast"] = {
                    "message": "Categoria alterada com sucesso",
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

@st.dialog("Excluir Categoria", width="small")
def del_dialog():
    st.write("Tem certeza que deseja excluir as categorias selecionadas?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Sim", use_container_width=True, type="primary"):
            try:
                delete_categoria(int(selecionados["id"].iloc[0]))
                st.session_state["toast"] = {
                    "message": "Categoria excluída com sucesso",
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


def create_categoria(categoria: CategoriaCreate):
    result = _categoriaService.create(categoria)
    return result

def update_categoria(categoria: CategoriaUpdate):
    result = _categoriaService.update(categoria)
    return result

def delete_categoria(id: int):
    result = _categoriaService.delete(id)
    return result
       