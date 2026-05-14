import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Despesas",
    page_icon="💵",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.title("Despesas Mensais")
st.caption("Gerencie as despesas de suas transações financeiras. Adicione, edite ou exclua despesas para organizar melhor suas finanças.")

despesasDF = pd.DataFrame(
    [
    {

        "id": 1,
        "descricao": "Conta de luz do apto 202",
        "categoria": "Conta de Luz",
        "diaCobranca": 10,
        "valor": 230.00,
    },
    {
        "id": 2,
        "descricao": "Conta de luz do Gran Royalle",
        "categoria": "Conta de Luz",
        "diaCobranca":8,
        "valor": 40.00,
    },
    {   
        "id": 3,
        "descricao": "Internet do apto 202",
        "categoria": "Internet",
        "diaCobranca": 5,
        "valor": 155.00,
    },
    {
        "id": 4,
        "descricao": "Internet Gran Royalle",
        "categoria": "Internet",
        "diaCobranca": 15,
        "valor": 220.00,
    }
    ]
)

filtrar = st.toggle("Despesas de hoje", value=False)

if filtrar:
    despesasDF = despesasDF[despesasDF["diaCobranca"] == datetime.now().day]

# edited = st.data_editor(
#     despesasDF.copy(),
#     use_container_width=True,
#     column_config={
#         "selected": st.column_config.CheckboxColumn(
#             "Selecionar",
#             help="Marque para selecionar este item",
#         ),
#         "id": st.column_config.NumberColumn("ID", disabled=True),
#         "descricao": st.column_config.TextColumn("Descrição", disabled=True),
#         "categoria": st.column_config.TextColumn("Categoria", disabled=True),
#         "diaCobranca": st.column_config.NumberColumn("Dia de Cobrança", disabled=True),
#         "valor": st.column_config.NumberColumn("Valor", disabled=True),

#     },
#     disabled=["id", "categoria", "descricao", "diaCobranca", "valor"],
#     hide_index=True,
# )
edited = st.dataframe(
    despesasDF,
    key="despesas",
    on_select="rerun",
    selection_mode=["single-row"],
    column_config={
        "id": st.column_config.NumberColumn("ID", disabled=True),
        "descricao": st.column_config.TextColumn("Descrição", disabled=True),
        "categoria": st.column_config.TextColumn("Categoria", disabled=True),
        "diaCobranca": st.column_config.NumberColumn("Dia de Cobrança", disabled=True),
        "valor": st.column_config.NumberColumn("Valor", disabled=True),
    },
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
        # selecionar do banco de dados
        categoria = [
            (1, "Conta de Luz"),
            (2, "Internet"),
            (3, "Alimentação"),
            (4, "Transporte"),
            (5, "Lazer"),
        ]

        opcoes = {descricao: id for id, descricao in categoria}

        idCategoriaSelecionada = st.selectbox(
            "Categoria",
            options=list(opcoes.keys()))
        idCategoria = opcoes.get(idCategoriaSelecionada, opcoes[list(opcoes.keys())[0]]) if idCategoriaSelecionada else opcoes[list(opcoes.keys())[0]]

        descricao = st.text_input("Descrição")
        diaCobranca = st.number_input("Dia de Cobrança", min_value=1, max_value=31, value=1)
        valor = st.number_input("Valor", min_value=0.01, value=0.01, step=0.01)


        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        if submitted:
            # incluir no banco de dados
            data = {
                "id": len(despesasDF) + 1,
                "categoria": idCategoria,
                "descricao": descricao,
                "diaCobranca": diaCobranca,
                "valor": valor,
            }   
            st.write(data)
            st.success("Desepesa adicionada com sucesso!")


@st.dialog("Alterar Desepesa", width="small")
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

        opcoes = {descricao: id for id, descricao in categoria}
        opcoes_key = list(opcoes.keys())

        default_desc = selecionados.iloc[0]["categoria"]
        index_deault = opcoes_key.index(default_desc) if default_desc in opcoes_key else 0

        idCategoriaSelecionada = st.selectbox(
            "Categoria", 
            options=opcoes_key, 
            index=index_deault
        )
        idCategoria = opcoes.get(idCategoriaSelecionada, opcoes[opcoes_key[0]]) if idCategoriaSelecionada else opcoes[opcoes_key[0]]

        id = selecionados.iloc[0]["id"]
        descricao = st.text_input("Descrição", value=selecionados.iloc[0]["descricao"])
        diaCobranca = st.number_input("Dia de Cobrança", min_value=1, max_value=31, value=selecionados.iloc[0]["diaCobranca"])
        valor = st.number_input("Valor", min_value=0.01, value=selecionados.iloc[0]["valor"], step=0.01)

        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        
        if submitted:
            data = {
                "id": id,
                "categoria": idCategoria,
                "descricao": descricao,
                "diaCobranca": diaCobranca,
                "valor": valor,
            }   
            st.write(data)
            st.success("Desepesa alterada com sucesso!")

@st.dialog("Excluir Desepesa", width="small")
def del_dialog():
    st.write("Tem certeza que deseja excluir as despesas selecionadas?")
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
