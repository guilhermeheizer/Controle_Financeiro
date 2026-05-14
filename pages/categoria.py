import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Categorias",
    page_icon="🏷️",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.title("Categorias")
st.caption("Gerencie as categorias de suas transações financeiras. Adicione, edite ou exclua categorias para organizar melhor suas finanças.")

categoriasDF = pd.DataFrame(
    [
    { 
        "id": 1,
        "tipoCategoria": "Saída",
        "descricao": "Conta de luz",
    },
    {  
        "id": 2,
        "tipoCategoria": "Salário",
        "descricao": "Salário",
    },
    {      
        "id": 3,
        "tipoCategoria": "Entrada",
        "descricao": "Prestação de serviço",
    }
    ]
)

# edited = st.data_editor(
#     categoriasDF.copy(),
#     use_container_width=True,
#     column_config={
#         "selected": st.column_config.CheckboxColumn(
#             "Selecionar",
#             help="Marque para selecionar este item",
#         ),
#         "id": st.column_config.NumberColumn("ID", disabled=True),
#         "tipoCategoria": st.column_config.TextColumn("Tipo de Categoria", disabled=True),
#         "descricao": st.column_config.TextColumn("Descrição", disabled=True),
#     },
#     disabled=["id", "tipoCategoria", "descricao"],
#     hide_index=True,
# )

edited = st.dataframe(
    categoriasDF,
    key="categorias",
    on_select="rerun",
    selection_mode=["single-row"],
    column_config={
        "id": st.column_config.NumberColumn("ID", disabled=True),
        "tipoCategoria": st.column_config.TextColumn("Tipo de Categoria", disabled=True),
        "descricao": st.column_config.TextColumn("Descrição", disabled=True),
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
        # selecionar do banco de dados
        tiposcategoria = [
            (1, "Entrada"),
            (2, "Saída"),
        ]

        opcoes = {descricao: id for id, descricao in tiposcategoria}

        idTipoCategoriaSelecionada = st.selectbox(
            "Tipo de Categoria",
            options=list(opcoes.keys()))
        descricao = st.text_input("Descrição")
        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        if submitted:
            # incluir no banco de dados
            data = {
                "id": len(categoriasDF) + 1,
                "tipoCategoria": idTipoCategoriaSelecionada,
                "descricao": descricao,
            }   
            st.write(data)
            st.success("Categoria adicionada com sucesso!")


@st.dialog("Alterar Categoria", width="small")
def edit_dialog():
    if selecionados.empty:
        return

    with st.form("edit_form", clear_on_submit=False):
        # ✅ TUDO dentro do form agora
        tiposcategoria = [
            (1, "Entrada"),
            (2, "Saída"),
        ]

        opcoes = {descricao: id for id, descricao in tiposcategoria}
        opcoes_key = list(opcoes.keys())

        default_desc = selecionados.iloc[0]["tipoCategoria"]
        index_deault = opcoes_key.index(default_desc) if default_desc in opcoes_key else 0

        idTipoCategoriaSelecionado = st.selectbox(
            "Tipo de Categoria", 
            options=opcoes_key, 
            index=index_deault
        )
        idTipoCategoria = opcoes.get(idTipoCategoriaSelecionado, opcoes[opcoes_key[0]]) if idTipoCategoriaSelecionado else opcoes[opcoes_key[0]]

        descricao = st.text_input("Descrição", value=selecionados.iloc[0]["descricao"])
        
        submitted = st.form_submit_button("Salvar", type="primary", use_container_width=True)
        
        if submitted:
            data = {
                "tipoCategoria": idTipoCategoria,
                "descricao": descricao,
            }   
            st.write(data)
            st.success("Categoria alterada com sucesso!")

@st.dialog("Excluir Categoria", width="small")
def del_dialog():
    st.write("Tem certeza que deseja excluir as categorias selecionadas?")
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
