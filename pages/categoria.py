import streamlit as st
import pandas as pd
from _services.CategoriaService import CategoriaService
from _services.TipoCategoriaService import TipoCategoriaService
from models.CategoriaDTO import CategoriaCreate, CategoriaUpdate
from requests import HTTPError, RequestException
from pydantic import ValidationError
from types import SimpleNamespace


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

tiposcategoria = [(x.id, x.Descricao) for x in _tipoCategoriaService.list()]

rows = [x.model_dump() for x in _categoriaService.list()]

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
        # ids = [id_ for id_, _ in tiposcategoria]
        # desc_map = dict(tiposcategoria)
        
        # default_id = int(selecionados.iloc[0]["idTipoCategoria"])
        # index_default = ids.index(default_id) if default_id in ids else 0
        opcoes = {descricao: id for id, descricao in tiposcategoria}

        idTipoCategoriaSelecionada = st.selectbox("Tipo de Categoria", options=list(opcoes.keys()))
        idTipoCategoria = opcoes.get(idTipoCategoriaSelecionada, list(opcoes.values())[0]) if idTipoCategoriaSelecionada else list(opcoes.values())[0]

        descricao = st.text_input("Descrição")
        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        if submitted:      
            cc = CategoriaCreate(IdTipoCategoria=idTipoCategoria, Descricao=(descricao or ""))
            _, err = create_categoria(cc) # Chama a função de criação e captura o erro, se houver
            if err:
                st.toast({err}, icon="🚨")
            else:
                st.toast("Categoria criada com sucesso!", icon="✅")
                st.rerun()


@st.dialog("Alterar Categoria", width="small")
def edit_dialog():
    if selecionados.empty:
        return

    with st.form("edit_form", clear_on_submit=False):

        opcoes = {descricao: id for id, descricao in tiposcategoria}
        opcoes_key = list(opcoes.keys())

        default_desc = selecionados.iloc[0]["TipoCategoriaDescricao"]
        index_deault = opcoes_key.index(default_desc) if default_desc in opcoes_key else 0

        idTipoCategoriaSelecionado = st.selectbox(
            "Tipo de Categoria", 
            options=opcoes_key, 
            index=index_deault
        )
        idTipoCategoria = opcoes.get(idTipoCategoriaSelecionado, opcoes[opcoes_key[0]]) if idTipoCategoriaSelecionado else opcoes[opcoes_key[0]]
        id = int(selecionados["id"].iloc[0])
        descricao = st.text_input("Descrição", value=selecionados.iloc[0]["Descricao"])
        
        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        
        if submitted:
            categoria_up = CategoriaUpdate(id=id, IdTipoCategoria=idTipoCategoria, Descricao=(descricao or "")) # Cria um objeto CategoriaUpdate com os dados do formulário
            _, err = update_categoria(categoria_up) # Chama a função de atualização e captura o erro, se houver
            if err:
                st.toast({err}, icon="🚨")
            else:
                st.toast("Categoria atualizada com sucesso!", icon="✅")
                st.rerun()

@st.dialog("Excluir Categoria", width="small")
def del_dialog():
    st.write("Tem certeza que deseja excluir as categorias selecionadas?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Sim", use_container_width=True, type="primary"):
            _, err = delete_categoria(int(selecionados["id"].iloc[0]))
            if err:
                st.toast({err}, icon="🚨")
            else:
                st.toast("Categoria excluída com sucesso!", icon="✅")
                st.rerun()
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
    try:
        result = _categoriaService.create(categoria)
        return result, None
    except HTTPError as e:
        response = getattr(e, "response", None)
        status_code = getattr(response, "status_code", None)
        if response is not None:
            try:
                mensagem_erro = SimpleNamespace(**(response.json() or {})).detail
                detail_error = getattr(mensagem_erro, "detail", response.text)
            except ValueError:
                detail_error = getattr(response, "text", str(response))
            return None, f"Erro HTTP {status_code}: {detail_error}"
        return None, f"Erro HTTP: {str(e)}"
    except RequestException as e:
        return None, f"Erro de requisição: {str(e)}"
    except ValidationError as e:
        return None, f"Erro de validação dos dadso: {str(e)}"
    except ValueError as e:
        return None, f"Erro de valor: {str(e)}"
    except Exception as e:
        return None, f"Erro inesperado: {str(e)}"

def update_categoria(categoria: CategoriaUpdate):
    try:
        result = _categoriaService.update(categoria)
        return result, None
    except HTTPError as e:
        response = getattr(e, "response", None)
        status_code = getattr(response, "status_code", None)
        if response is not None:
            try:
                mensagem_erro = SimpleNamespace(**(response.json() or {})).detail
                detail_error = getattr(mensagem_erro, "detail", response.text)
            except ValueError:
                detail_error = getattr(response, "text", str(response))
            return None, f"Erro HTTP {status_code}: {detail_error}"
        return None, f"Erro HTTP: {str(e)}"
    except RequestException as e:
        return None, f"Erro de requisição: {str(e)}"
    except ValidationError as e:
        return None, f"Erro de validação dos dadso: {str(e)}"
    except ValueError as e:
        return None, f"Erro de valor: {str(e)}"
    except Exception as e:
        return None, f"Erro inesperado: {str(e)}"

def delete_categoria(id: int):
    try:
        result = _categoriaService.delete(id)
        return result, None
    except HTTPError as e:
        response = getattr(e, "response", None)
        status_code = getattr(response, "status_code", None)
        if response is not None:
            try:
                mensagem_erro = SimpleNamespace(**(response.json() or {})).detail
                detail_error = getattr(mensagem_erro, "detail", response.text)
            except ValueError:
                detail_error = getattr(response, "text", str(response))
            return None, f"Erro HTTP {status_code}: {detail_error}"
        return None, f"Erro HTTP: {str(e)}"
    except RequestException as e:
        return None, f"Erro de requisição: {str(e)}"
    except ValidationError as e:
        return None, f"Erro de validação dos dadso: {str(e)}"
    except ValueError as e:
        return None, f"Erro de valor: {str(e)}"
    except Exception as e:
        return None, f"Erro inesperado: {str(e)}"        