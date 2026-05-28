import streamlit as st
import pandas as pd
from datetime import datetime
from _services.DespesaService import DespesaService
from _services.CategoriaService import CategoriaService
from models.DespesaDTO import DespesaCreate, DespesaUpdate
from requests import HTTPError, RequestException
from pydantic import ValidationError
from types import SimpleNamespace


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

categorias = [(x.id, x.Descricao) for x in _categoriaService.list()]

rows = [x.model_dump() for x in _despesaService.list()] # Acessar o método list() do serviço de despesas para obter os dados

despesasDF = pd.DataFrame(rows)

filtrar = st.toggle("Despesas de hoje", value=False)

if filtrar:
    despesasDF = despesasDF[despesasDF["diaCobranca"] == datetime.now().day]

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
            cc = DespesaCreate(IdCategoria=idCategoria, Descricao=(descricao or ""), DiaCobranca=diaCobranca, Valor=valor)
            _, err = create_despesa(cc) # Chama a função de criação e captura o erro, se houver
            if err:
                st.toast({err}, icon="🚨")
            else:
                st.toast("Despesa criada com sucesso!", icon="✅")
                st.rerun()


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
            cc = DespesaUpdate(id=id, IdCategoria=idCategoria, Descricao=(descricao or ""), DiaCobranca=diaCobranca, Valor=valor)
            _, err = update_despesa(cc) # Chama a função de criação e captura o erro, se houver
            if err:
                st.toast({err}, icon="🚨")
            else:
                st.toast("Despesa alterada com sucesso!", icon="✅")
                st.rerun()

@st.dialog("Excluir Desepesa", width="small")
def del_dialog():
    st.write("Tem certeza que deseja excluir as despesas selecionadas?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Sim", use_container_width=True, type="primary"):
            _, err = delete_despesa(int(selecionados["id"].iloc[0])) # Chama a função de exclusão e captura o erro, se houver
            if err:
                st.toast({err}, icon="🚨")
            else:
                st.toast("Despesa excluída com sucesso!", icon="✅")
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


def create_despesa(despesa: DespesaCreate):
    try:
        result = _despesaService.create(despesa)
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

def update_despesa(despesa: DespesaUpdate):
    try:
        result = _despesaService.update(despesa)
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

def delete_despesa(id: int):
    try:
        result = _despesaService.delete(id)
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