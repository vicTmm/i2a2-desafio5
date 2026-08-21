import streamlit as st
import json
import os
import time
from dotenv import load_dotenv
from crew_orchestrator import run_insurance_pipeline

# Carrega variáveis de ambiente do arquivo .env (caso exista)
load_dotenv()

st.set_page_config(page_title="Comunicação Proativa de Seguros", page_icon="🛡️", layout="wide")

st.title("🛡️ Sistema de Comunicação Proativa com o Segurado")
st.markdown("""
Esta aplicação demonstra o MVP do **Desafio 5**.
O sistema monitora dados climáticos e usa agentes de IA (Gemini) para analisar o risco 
de sinistros e gerar alertas personalizados para os clientes antes que o problema ocorra.
""")

st.sidebar.header("Informações do Projeto")
st.sidebar.markdown("Desenvolvido para o i2a2 - Desafio 5")

# Carregar base de clientes
@st.cache_data
def load_customers():
    with open("data/customers.json", "r", encoding="utf-8") as f:
        return json.load(f)

try:
    customers = load_customers()
except Exception as e:
    st.error(f"Erro ao carregar banco de dados de clientes: {e}")
    customers = []

# Exibir clientes
st.subheader("👥 Base de Clientes (Simulada)")
st.dataframe(customers, use_container_width=True)

st.markdown("---")
st.subheader("🚀 Executar Análise e Geração de Alertas")

if st.button("Iniciar Análise de Riscos e Geração de Comunicação", type="primary"):
    if not os.environ.get("GOOGLE_API_KEY"):
        st.error("Chave da API não encontrada! Certifique-se de configurar a variável GOOGLE_API_KEY no arquivo .env antes de executar.")
    else:
        st.info("Iniciando a equipe de agentes. Isso pode levar alguns minutos...")
        
        progress_bar = st.progress(0)
        results_container = st.container()
        
        for i, customer in enumerate(customers):
            with st.spinner(f"Analisando cliente: {customer['nome']} ({customer['cidade']})..."):
                try:
                    # Executa o pipeline da crew para o cliente
                    result = run_insurance_pipeline(customer)
                    
                    with results_container:
                        st.markdown(f"### Resultado para: {customer['nome']}")
                        st.markdown(f"**Tipo de Seguro:** {customer['tipo_seguro']} | **Localização:** {customer['cidade']}")
                        st.info(result)
                        st.divider()
                        
                except Exception as e:
                    st.error(f"Erro ao processar cliente {customer['nome']}: {e}")
            
            # Atualiza barra de progresso
            progress_bar.progress((i + 1) / len(customers))
            
        st.success("Análise concluída para todos os clientes!")
