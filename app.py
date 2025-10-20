import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Controle de Despesas", layout="wide")

ARQUIVO = "despesas.xlsx"

def criar_planilha():
    meses = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
             "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
    with pd.ExcelWriter(ARQUIVO) as writer:
        for mes in meses:
            df = pd.DataFrame(columns=["Data", "Categoria", "Descrição", "Valor"])
            df.to_excel(writer, sheet_name=mes, index=False)

def carregar_dados():
    if not os.path.exists(ARQUIVO):
        criar_planilha()
    dados = pd.read_excel(ARQUIVO, sheet_name=None)
    return dados

def salvar_dados(dados):
    with pd.ExcelWriter(ARQUIVO) as writer:
        for mes, df in dados.items():
            df.to_excel(writer, sheet_name=mes, index=False)

st.title("💰 Controle de Despesas")
st.write("Gerencie suas despesas mensais de forma simples e visual.")

dados = carregar_dados()
mes = st.selectbox("Selecione o mês", list(dados.keys()))

with st.expander("➕ Adicionar nova despesa"):
    data = st.date_input("Data", datetime.now())
    categoria = st.selectbox("Categoria", ["Alimentação", "Transporte", "Lazer", "Moradia", "Outros"])
    descricao = st.text_input("Descrição")
    valor = st.number_input("Valor (R$)", min_value=0.0, step=0.01)

    if st.button("Adicionar"):
        nova = pd.DataFrame([[data, categoria, descricao, valor]],
                            columns=["Data", "Categoria", "Descrição", "Valor"])
        dados[mes] = pd.concat([dados[mes], nova], ignore_index=True)
        salvar_dados(dados)
        st.success("✅ Despesa adicionada!")

st.subheader(f"📊 Despesas de {mes}")
st.dataframe(dados[mes])

total_mes = dados[mes]["Valor"].sum() if not dados[mes].empty else 0
st.metric(f"Total de {mes}", f"R$ {total_mes:,.2f}")

st.subheader("📅 Resumo Anual")
resumo = pd.DataFrame({
    "Mês": list(dados.keys()),
    "Total (R$)": [dados[m]["Valor"].sum() for m in dados.keys()]
})
st.table(resumo)
st.metric("💵 Total Anual", f"R$ {resumo['Total (R$)'].sum():,.2f}")
