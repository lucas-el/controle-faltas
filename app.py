import streamlit as st
import pandas as pd
import json
import os
from datetime import date

# Configuração da página
st.set_page_config(page_title="Controle de Faltas", page_icon="🎓", layout="wide")

DB_FILE = "dados_faltas.json"

def carregar_dados():
    if not os.path.exists(DB_FILE):
        return {"disciplinas": {}, "faltas": []}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def salvar_dados(dados):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)

dados = carregar_dados()

st.title("🎓 Controle de Presença Universitária")

tab_registrar, tab_status, tab_config = st.tabs([
    "➕ Registrar Falta", 
    "📊 Visão Geral e Histórico", 
    "⚙️ Configurar Disciplinas"
])

# --- ABA 1: REGISTRAR FALTA ---
with tab_registrar:
    st.subheader("Registrar Nova Falta")
    disciplinas_nomes = list(dados["disciplinas"].keys())
    
    if not disciplinas_nomes:
        st.warning("Cadastre suas disciplinas na aba 'Configurar Disciplinas' antes de registrar faltas.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            disc_selecionada = st.selectbox("Selecione a Disciplina", disciplinas_nomes)
        with col2:
            data_falta = st.date_input("Data da Falta", value=date.today(), format="DD/MM/YYYY")
            
        qtd_aulas = st.number_input("Quantidade de aulas no dia", min_value=1, max_value=4, value=2)
        
        if st.button("Salvar Falta", type="primary"):
            for _ in range(qtd_aulas):
                dados["faltas"].append({
                    "disciplina": disc_selecionada,
                    "data": str(data_falta)
                })
            salvar_dados(dados)
            st.success(f"Falta registrada com sucesso em {disc_selecionada} ({data_falta.strftime('%d/%m/%Y')})!")

# --- ABA 2: VISÃO GERAL & HISTÓRICO ---
with tab_status:
    st.subheader("Situação por Disciplina")
    
    if not dados["disciplinas"]:
        st.info("Nenhuma disciplina cadastrada.")
    else:
        for nome_disc, info in dados["disciplinas"].items():
            horas_totais = info["horas"]
            max_faltas = int(horas_totais * 0.30)
            faltas_atuais = sum(1 for f in dados["faltas"] if f["disciplina"] == nome_disc)
            
            pct_gasta = (faltas_atuais / max_faltas * 100) if max_faltas > 0 else 0
            restantes = max(0, max_faltas - faltas_atuais)
            
            with st.container(border=True):
                col_info1, col_info2, col_info3 = st.columns([2, 1, 1])
                col_info1.markdown(f"### **{nome_disc}** ({horas_totais}h)")
                col_info2.metric("Faltas Cometidas", f"{faltas_atuais} / {max_faltas}")
                col_info3.metric("Faltas Restantes", f"{restantes}")
                
                progresso = min(pct_gasta / 100, 1.0)
                st.progress(progresso)
                
                if pct_gasta >= 100:
                    st.error(f"⚠️ Limite de 30% atingido/estourado ({pct_gasta:.1f}% gasto)!")
                elif pct_gasta >= 70:
                    st.warning(f"Atenção: Você já usou {pct_gasta:.1f}% do seu limite de faltas.")
                else:
                    st.success(f"Situação regular: {pct_gasta:.1f}% do limite utilizado.")
                    
        st.divider()
        st.subheader("Histórico Completo de Faltas")
        
        if dados["faltas"]:
            df_faltas = pd.DataFrame(dados["faltas"])
            df_faltas["data"] = pd.to_datetime(df_faltas["data"]).dt.strftime("%d/%m/%Y")
            df_faltas.rename(columns={"disciplina": "Disciplina", "data": "Data"}, inplace=True)
            
            st.dataframe(df_faltas, use_container_width=True)
            
            # Opção para remover última falta ou limpar
            if st.button("🗑️ Desfazer Última Falta Registrada"):
                dados["faltas"].pop()
                salvar_dados(dados)
                st.rerun()
        else:
            st.caption("Nenhuma falta registrada até o momento.")

# --- ABA 3: CONFIGURAR DISCIPLINAS ---
with tab_config:
    st.subheader("Adicionar Disciplina")
    col_cad1, col_cad2 = st.columns([2, 1])
    with col_cad1:
        novo_nome = st.text_input("Nome da Disciplina (ex: Fenômenos de Transporte)")
    with col_cad2:
        horas = st.selectbox("Carga Horária Semestral (Horas)", [15, 30, 45, 60, 90, 120], index=3)
        
    if st.button("Cadastrar Disciplina"):
        if novo_nome.strip():
            dados["disciplinas"][novo_nome.strip()] = {"horas": horas}
            salvar_dados(dados)
            st.success(f"Disciplina '{novo_nome}' adicionada!")
            st.rerun()
        else:
            st.error("Informe um nome válido.")
            
    st.divider()
    st.subheader("Disciplinas Existentes")
    if dados["disciplinas"]:
        for nome in list(dados["disciplinas"].keys()):
            col_d1, col_d2 = st.columns([4, 1])
            col_d1.write(f"• **{nome}** — {dados['disciplinas'][nome]['horas']}h semestrais (Máx. permitido: {int(dados['disciplinas'][nome]['horas']*0.3)} faltas)")
            if col_d2.button("Remover", key=f"del_{nome}"):
                del dados["disciplinas"][nome]
                dados["faltas"] = [f for f in dados["faltas"] if f["disciplina"] != nome]
                salvar_dados(dados)
                st.rerun()