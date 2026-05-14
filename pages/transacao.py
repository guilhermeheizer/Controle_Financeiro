import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Despesas",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Transações")
st.caption("Gerencie as transações financeiras. Adicione, edite ou exclua transações para organizar melhor suas finanças.")

transacoesDF = pd.DataFrame(
    [
    {  
        "id": 1,
        "categoria": "Prestação de Serviço",
        "despesa": None,
        "descricao": "Prestação de serviço de consultoria financeira",
        "valor": 230.00,
        "dataTransacao": "15/04/2026",
    },
    {
        "id": 2,
        "categoria": "Alimentação",
        "despesa": "Almoço",
        "descricao": "Almoço no restaurante do Titio",
        "valor": 30.00,
        "dataTransacao": "15/04/2026",
    },
    {  
        "id": 3,
        "categoria": "Salário",
        "despesa": None,
        "descricao": None,
        "valor": 6730.00,
        "dataTransacao": "15/04/2026",
    }
    ]
)


# edited = st.data_editor(
#     transacoesDF.copy(),
#     use_container_width=True,
#     column_config={
#         "selected": st.column_config.CheckboxColumn(
#             "Selecionar",
#             help="Marque para selecionar este item",
#         ),
#         "id": st.column_config.NumberColumn("ID", disabled=True),
#         "categoria": st.column_config.TextColumn("Categoria", disabled=True),
#         "despesa": st.column_config.TextColumn("Despesa", disabled=True),
#         "descricao": st.column_config.TextColumn("Descrição", disabled=True),
#         "valor": st.column_config.NumberColumn("Valor", disabled=True),
#         "dataTransacao": st.column_config.TextColumn("Data da Transação", disabled=True),
#     },
#     disabled=["id", "categoria", "despesa", "descricao", "valor"],
#     hide_index=True,
# )

edited = st.dataframe(
    transacoesDF,
    key="transacoes",
    on_select="rerun",
    selection_mode=["single-row"],
    column_config={
        "id": st.column_config.NumberColumn("ID", disabled=True),
        "categoria": st.column_config.TextColumn("Categoria", disabled=True),
        "despesa": st.column_config.TextColumn("Despesa", disabled=True),
        "descricao": st.column_config.TextColumn("Descrição", disabled=True),
        "valor": st.column_config.NumberColumn("Valor", disabled=True),
        "dataTransacao": st.column_config.TextColumn("Data da Transação", disabled=True),
    },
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
    with st.form("add_form", clear_on_submit=False):
        # selecionar do banco de dados
        categoria = [
            (1, "Conta de Luz"),
            (2, "Internet"),
            (3, "Alimentação"),
            (4, "Transporte"),
            (5, "Lazer"),
        ]

        despesas = [
             (1, "Conta de luz do apto 202"),
            (2, "Internet do apto 202"),
            (3, "Almoço no restaurante do Titio"),
            (4, "Prestação de serviço de consultoria financeira"),
            (5, "Salário"),
        ]

        opcoesCategoria = {descricao: id for id, descricao in categoria}

        idCategoriaSelecionada = st.selectbox(
            "Categoria",
            options=list(opcoesCategoria.keys()))
        idCategoria = opcoesCategoria.get(idCategoriaSelecionada, opcoesCategoria[list(opcoesCategoria.keys())[0]]) if idCategoriaSelecionada else opcoesCategoria[list(opcoesCategoria.keys())[0]]

        opcoesDespesa = {descricao: id for id, descricao in despesas}

        idDespesaSelecionada = st.selectbox(
            "Despesa",
            options=list(opcoesDespesa.keys()))
        idDespesa = opcoesDespesa.get(idDespesaSelecionada, opcoesDespesa[list(opcoesDespesa.keys())[0]]) if idDespesaSelecionada else opcoesDespesa[list(opcoesDespesa.keys())[0]]


        descricao = st.text_input("Descrição")
        valor = st.number_input("Valor", min_value=0.01, value=0.01, step=0.01)


        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        if submitted:
            # incluir no banco de dados
            data = {
                "id": len(transacoesDF) + 1,
                "idCategoria": idCategoria,
                "idDespesa": idDespesa,
                "descricao": descricao,
                "valor": valor,
            }   
            st.write(data)
            st.success("Transação adicionada com sucesso!")


@st.dialog("Alterar Transação", width="small")
def edit_dialog():
    if selecionados.empty:
        return

    with st.form("edit_form", clear_on_submit=False):
        # selecionar do banco de dados
        categoria = [
            (1, "Conta de Luz"),
            (2, "Internet"),
            (3, "Alimentação"),
            (4, "Transporte"),
            (5, "Lazer"),
        ]

        despesas = [
            (1, "Conta de luz do apto 202"),
            (2, "Internet do apto 202"),
            (3, "Almoço no restaurante do Titio"),
            (4, "Prestação de serviço de consultoria financeira"),
            (5, "Salário"),
        ]

        opcoesCategoria = {descricao: id for id, descricao in categoria}

        idCategoriaSelecionada = st.selectbox(
            "Categoria",
            options=list(opcoesCategoria.keys()))
        idCategoria = opcoesCategoria.get(idCategoriaSelecionada, opcoesCategoria[list(opcoesCategoria.keys())[0]]) if idCategoriaSelecionada else opcoesCategoria[list(opcoesCategoria.keys())[0]]

        opcoesDespesa = {descricao: id for id, descricao in despesas}

        idDespesaSelecionada = st.selectbox(
            "Despesa",
            options=list(opcoesDespesa.keys()))
        idDespesa = opcoesDespesa.get(idDespesaSelecionada, opcoesDespesa[list(opcoesDespesa.keys())[0]]) if idDespesaSelecionada else opcoesDespesa[list(opcoesDespesa.keys())[0]]

        id = selecionados.iloc[0]["id"]
        descricao = st.text_input("Descrição")
        valor = st.number_input("Valor", min_value=0.01, value=0.01, step=0.01)

        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        
        if submitted:
            data = {
                "id": id,
                "idCategoria": idCategoria,
                "idDespesa": idDespesa,
                "descricao": descricao,
                "valor": valor,
            }   
            st.write(data)
            st.success("Transação alterada com sucesso!")

@st.dialog("Excluir Transação", width="small")
def del_dialog():
    st.write("Tem certeza que deseja excluir as transações selecionadas?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Sim", use_container_width=True, type="primary"):
            st.write(int(selecionados["id"].iloc[0]))
    with col2:
        if st.button("Não", use_container_width=True):
            st.rerun()


if add_clicked:
    add_dialog()

if edit_clicked:
    edit_dialog()

if delete_clicked:
    del_dialog()
