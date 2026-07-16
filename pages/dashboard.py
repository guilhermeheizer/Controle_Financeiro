import streamlit as st
import pandas as pd
from matplotlib import pyplot as plt
import plotly.graph_objects as go
from _services.GraficosService import GraficosService
from guards.auth_guard import auth_guard
import requests
from pydantic import ValidationError
from helpers.errorHelper import message_error
from datetime import datetime, date

auth_guard()

# Este trecho de código tem o objetivo de mostrar, por exemplo, a mensagem na inclusão "message": "Transação incluída com sucesso".
# porque ao realizar a inclusão com sucesso, colocar a mensagem em session_state e executar o comando "st.rerun()". 
# Este comando recarrega a página e como a variável "toast" esta carregar, então vai aparecer no canto superior direito a mensagem
toast = st.session_state.pop("toast", None)
if toast:
    st.toast(toast["message"], icon=toast["icon"])

_graficos_service = GraficosService() # Cria uma instância do serviço de gráficos para obter os dados necessários para exibir os gráficos no dashboard


# data_json = {
#     "dashboard": {
#         "resumo": {
#             "quantidade_entradas": 128,
#             "quantidade_saidas": 95,
#             "despesas_mensal": 540.94
#         },
#         "graficos": {
#             "gastos_por_categoria": {
#                 "titulo": "Distribuição de gastos por categoria",
#                 "dados": [
#                     {"categoria": "Alimentação", "valor": 1850.75},
#                     {"categoria": "Transporte", "valor": 950.30},
#                     {"categoria": "Moradia", "valor": 2400.00},
#                     {"categoria": "Lazer", "valor": 620.40},
#                     {"categoria": "Educação", "valor": 480.20},
#                     {"categoria": "Saúde", "valor": 119.90}
#                 ]
#             },
#             "gastos_por_mes": {
#                 "titulo": "Gastos mensais ao longo do ano",
#                 "dados": [
#                     {"mes": "Jan", "valor": 1200.00},
#                     {"mes": "Fev", "valor": 950.00},
#                     {"mes": "Mar", "valor": 1100.00},
#                     {"mes": "Abr", "valor": 1600.00},
#                     {"mes": "Mai", "valor": 1400.00},
#                     {"mes": "Jun", "valor": 1700.00},
#                     {"mes": "Jul", "valor": 1300.00},
#                     {"mes": "Ago", "valor": 1250.00},
#                     {"mes": "Set", "valor": 1350.00},
#                     {"mes": "Out", "valor": 1450.00},
#                     {"mes": "Nov", "valor": 1550.00},
#                     {"mes": "Dez", "valor": 1650.00}
#                 ]
#             },
#             "quantidade_despesas_mensais_por_categoria": {
#                 "titulo": "Quantidade de despesas mensais por categoria",
#                 "dados": [
#                     {"categoria": "Alimentação", "quantidade": 25},
#                     {"categoria": "Transporte", "quantidade": 15},
#                     {"categoria": "Moradia", "quantidade": 30},
#                     {"categoria": "Lazer", "quantidade": 10},
#                     {"categoria": "Educação", "quantidade": 20},
#                     {"categoria": "Saúde", "quantidade": 5}
#                 ]
#             },
#             "entradas_e_saidas_por_mes": {
#                 "titulo": "Comparação entre entradas e saídas por mês",
#                 "dados": [
#                     {"mes": "Jan", "entradas": 2000.00, "saidas": 1200.00},
#                     {"mes": "Fev", "entradas": 2100.00, "saidas": 950.00},
#                     {"mes": "Mar", "entradas": 2200.00, "saidas": 1100.00},
#                     {"mes": "Abr", "entradas": 2300.00, "saidas": 1600.00},
#                     {"mes": "Mai", "entradas": 2400.00, "saidas": 1400.00},
#                     {"mes": "Jun", "entradas": 2500.00, "saidas": 1700.00},
#                     {"mes": "Jul", "entradas": 2600.00, "saidas": 1300.00},
#                     {"mes": "Ago", "entradas": 2700.00, "saidas": 1250.00},
#                     {"mes": "Set", "entradas": 2800.00, "saidas": 1350.00},
#                     {"mes": "Out", "entradas": 2900.00, "saidas": 1450.00},
#                     {"mes": "Nov", "entradas": 3000.00, "saidas": 1550.00},
#                     {"mes": "Dez", "entradas": 3100.00, "saidas": 1650.00}
#                 ]
#             }
#         }
#     }
# }

def format_currency(value):
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

st.set_page_config(
    page_title="Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

today = date.today()
ano_escolhido = st.date_input(
    "Selecione a data inicial e final para o dashboard:",
    (date(today.year, 1, 1), date(today.year, 12, 31)),
    format="DD/MM/YYYY",
)
data_json = {}

try:
    if ano_escolhido:
        if isinstance(ano_escolhido, tuple):
            if len(ano_escolhido) == 2:
                data_inicio, data_fim = ano_escolhido
            else:
                data_inicio = data_fim = ano_escolhido[0]
        else:
            data_inicio = data_fim = ano_escolhido

        data_json = _graficos_service.get(data_inicio, data_fim).model_dump() # Obtém os dados do gráfico para o ano de 2024 usando o método get do serviço de gráficos, que retorna um dicionário contendo as informações necessárias para exibir os resumos e gráficos no dashboard. Neste exemplo, os dados são estáticos e não mudam com a seleção do ano, mas em uma implementação real, os dados poderiam ser dinâmicos e variar de acordo com o ano selecionado pelo usuário.
except ValidationError as e: # Erro da validação da models em usuarioDTO.py
    for err in e.errors():
        st.error(err["msg"])
    st.stop()
except requests.exceptions.HTTPError as e: # Se ocorrer erro no login da API
    msg = message_error(e)
    st.error(msg)
    st.stop()
except Exception as e:
    st.error(f"Ocorreu um erro inesperado: {str(e)}")
    st.stop()

# Este trecho não esta igual ao do vídeo: Tratamento erros de listas e formulários no minuto 10
# if not data_json or "dashboard" not in data_json:
#     st.error("Não foi possível carregar os dados do dashboard.")
#     st.stop()
# else:
dashboard = data_json["dashboard"] # Acessa o dicionário "dashboard" dentro do JSON para obter os dados necessários para exibir os resumos e gráficos.

st.title("Dashboard Resumo Financeiro")

dashboard = data_json["dashboard"] # Acessa o dicionário "dashboard" dentro do JSON para obter os dados necessários para exibir os resumos e gráficos.
resumo = dashboard["resumo"] # Acessa o dicionário "resumo" dentro do "dashboard" para obter os valores de quantidade de entradas, quantidade de saídas e despesas mensais, que serão exibidos usando o componente metric do Streamlit.
graficos = dashboard["graficos"] # Acessa o dicionário "graficos" dentro do "dashboard" para obter os dados necessários para criar os gráficos de gastos por categoria, gastos por mês, quantidade de despesas mensais por categoria e comparação entre entradas e saídas por mês, que serão exibidos usando os componentes de gráfico do Streamlit.


col1, col2, col3 = st.columns(3) # Cria três colunas para exibir os resumos
col1.metric("Quantidade de Entradas", resumo["quantidade_entradas"]) # Exibe a quantidade de entradas usando o componente metric
col2.metric("Quantidade de Saídas", resumo["quantidade_saidas"]) # Exibe a quantidade de saídas usando o componente metric
col3.metric("Despesas Mensais", format_currency(resumo["despesa_mensal"])) # Exibe as despesas mensais formatadas como moeda usando o componente metric

st.markdown("---") # Adiciona uma linha horizontal para separar os resumos dos gráficos

# Gráfico de Gastos por Categoria - Pie Chart usando Plotly
st.subheader(graficos["gastos_por_categoria"]["titulo"]) # Exibe o título do gráfico de gastos por categoria usando o componente subheader
df_categoria = pd.DataFrame(graficos["gastos_por_categoria"]["dados"]) # Cria um DataFrame a partir dos dados de gastos por categoria para facilitar a criação do gráfico

if "categoria" in df_categoria and "valor" in df_categoria:
    fig_categoria = go.Figure(
        data=[
            go.Pie(
                labels=df_categoria["categoria"],
                values=df_categoria["valor"],
                textinfo="label+percent",
                insidetextorientation="radial"
            )
        ],
        layout=go.Layout(
            title=graficos["gastos_por_categoria"]["titulo"]
        )
    )
    st.plotly_chart(fig_categoria)
else:
    st.info("Não há dados suficientes para exibir o gráfico por Categoria. ")

ordem_meses_graficos = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"] # Define a ordem dos meses para garantir que o gráfico seja exibido corretamente

# Gráfico de Gastos por Mês - Line Chart usando Streamlit
st.subheader(graficos["gastos_por_mes"]["titulo"]) # Exibe o título do gráfico de gastos por mês usando o componente subheader
df_mes = pd.DataFrame(graficos["gastos_por_mes"]["dados"]) # Cria um DataFrame a partir dos dados de gastos por mês para facilitar a criação do gráfico

if "mes" in df_mes:
    df_mes["mes"] = pd.Categorical(df_mes["mes"], categories=ordem_meses_graficos, ordered=True) # Converte a coluna "mes" para uma variável categórica com a ordem desejada
    df_mes = df_mes.sort_values("mes") # Ordena o DataFrame pela coluna "mes"
    st.line_chart(df_mes, x="mes", y="valor", use_container_width=True) # Exibe o gráfico de linhas usando o componente line_chart, configurando o índice para o mês e os valores para os gastos, sem ordenar os meses e ajustando a largura para preencher o espaço disponível
else:
    st.info("Não há dados suficientes para exibir o gráfico por Mês. ")

# Quantidade de Despesas Mensais por Categoria - Bar Chart usando Streamlit
st.subheader(graficos["quantidade_despesas_mensais_por_categoria"]["titulo"]) # Exibe o título do gráfico de gastos por mês usando o componente subheader
df_quantidade = pd.DataFrame(graficos["quantidade_despesas_mensais_por_categoria"]["dados"]) # Cria um DataFrame a partir dos dados de gastos por mês para facilitar a criação do gráfico

if "categoria" in df_quantidade and "quantidade" in df_quantidade:
    st.bar_chart(df_quantidade.set_index("categoria")["quantidade"], use_container_width=True) # Exibe o gráfico de barras usando o componente bar_chart, configurando o índice para o mês e os valores para os gastos, sem ordenar os meses e ajustando a largura para preencher o espaço disponível
else:
    st.info("Não há dados suficientes para exibir o gráfico por Quantidade. ")

# Gráfico de Comparação entre Entradas e Saídas por Mês - Line Chart usando Streamlit
st.subheader(graficos["entradas_e_saidas_por_mes"]["titulo"]) # Exibe o título do gráfico de comparação entre entradas e saídas por mês usando o componente subheader
df_entradas_saidas = pd.DataFrame(graficos["entradas_e_saidas_por_mes"]["dados"]) # Cria um DataFrame a partir dos dados de comparação entre entradas e saídas por mês para facilitar a criação do gráfico

if "mes" in df_entradas_saidas:
    df_entradas_saidas["mes"] = pd.Categorical(df_entradas_saidas["mes"], categories=ordem_meses_graficos, ordered=True) # Converte a coluna "mes" para uma variável categórica com a ordem desejada
    df_entradas_saidas = df_entradas_saidas.sort_values("mes") # Ordena o DataFrame pela coluna "mes"
    st.line_chart(df_entradas_saidas.set_index("mes")[["entrada", "saida"]], use_container_width=True) # Exibe o gráfico de linhas usando o componente line_chart, configurando o índice para o mês e os valores para as entradas e saídas, sem ordenar os meses e ajustando a largura para preencher o espaço disponível 
else:
    st.info("Não há dados suficientes para exibir o gráfico por Entradas e Saídas. ")