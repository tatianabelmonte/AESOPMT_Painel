import streamlit as st
import pandas as pd
from datetime import datetime

# Configuração da página do Repositório
st.set_page_config(page_title="Repositório ÆSOP - MT", layout="wide")

st.title("Repositório Centralizado e Dashboard de Operacionalização Local - ÆSOP MT")
st.markdown("---")

# Função para carregar e processar a tabela oficial do sistema (Cache para otimizar desempenho)
@st.cache_data
def carregar_dados():
    try:
        # Lê o arquivo CSV anexo (o separador da sua tabela é ponto e vírgula)
        df = pd.read_csv("tabela_2026_04_04.csv", sep=";", dtype=str, encoding="latin1")
        
        # Filtra para separar apenas a base do estado de Mato Grosso (MT)
        df_mt = df[df["UF"] == "MT"].copy()
        
        # O POP de Detecção exige isolar apenas os municípios com "Aviso = Sim"
        df_avisos_mt = df_mt[df_mt["Aviso AESOP"] == "Sim"].copy()
        
        return df_mt, df_avisos_mt
    except Exception as e:
        st.error(f"Erro ao carregar o arquivo tabela_2026_04_04.csv: {e}")
        return pd.DataFrame(), pd.DataFrame()

# Carregando os dados
df_mt, df_avisos_mt = carregar_dados()

# Menu de navegação correspondente aos eixos da estratégia
st.sidebar.title("Módulos de Vigilância")
menu = st.sidebar.radio("Navegação", [
    "Módulo 1: Detecção Precoce", 
    "Módulo 2: Verificação e Avaliação", 
    "Módulo 3: Monitoramento Continuado", 
    "Módulo 4: Resposta e Comunicação"
])

# ==========================================
# MÓDULO 1: DETECÇÃO PRECOCE
# ==========================================
if menu == "Módulo 1: Detecção Precoce":
    st.header("Módulo 1: Painel de Controle de Avisos")
    st.info("Rotina: Toda quinta-feira, até às 14h. Extração da plataforma AESOP e filtro por 'Aviso = Sim'.")
    
    st.subheader("Base de Municípios Sinalizados (Dados Oficiais AESOP)")
    
    # Se houver municípios sinalizados no Mato Grosso com Aviso = Sim
    if not df_avisos_mt.empty:
        # Seleciona colunas de interesse retiradas da tabela original
        df_exibicao = df_avisos_mt[["Região de Saúde", "Município?", "Aviso AESOP", "DQI", "Provável Sindrome Gripal na APS"]].copy()
        
        # Adiciona as colunas de controle operacional para o dashboard
        df_exibicao["Data de Detecção"] = datetime.now().strftime("%d/%m/%Y")
        df_exibicao["Status Notificação"] = "Pendente"
        
        st.dataframe(df_exibicao, use_container_width=True)
        
        if st.button("Disparar Notificações para Bases Regionais/Municipais"):
            st.success("E-mails padronizados disparados com sucesso via Dashboard Local!")
    else:
        st.success("✅ Nenhum município do estado de Mato Grosso apresentou 'Aviso AESOP = Sim' na base de dados carregada para esta semana epidemiológica.")
        
        # Mostrando a base geral do MT como visualização alternativa
        with st.expander("Ver base completa de Mato Grosso (Sem Avisos)"):
            st.dataframe(df_mt[["Região de Saúde", "Município?", "Aviso AESOP", "DQI", "Total de Atendimentos na APS"]], use_container_width=True)

# ==========================================
# MÓDULO 2: VERIFICAÇÃO E AVALIAÇÃO DE RISCO
# ==========================================
elif menu == "Módulo 2: Verificação e Avaliação":
    st.header("Módulo 2: Central de Verificação e Avaliação (Algoritmo AESOP)")
    st.info("Prazo limite: Até segunda-feira, às 16h.")
    
    # Popula o selectbox com os nomes reais dos municípios filtrados da tabela
    municipios_aviso = df_avisos_mt["Município?"].tolist() if not df_avisos_mt.empty else []
    
    if municipios_aviso:
        municipio_selecionado = st.selectbox("Selecione o Município para avaliar:", municipios_aviso)
        st.subheader(f"Formulário Eletrônico de Avaliação: {municipio_selecionado}")
        
        # Bloco 1: Perguntas Automáticas
        st.markdown("**BLOCO 1: Monitoramento Automático**")
        q1 = st.checkbox("1. Capacidade de Resposta: O município necessita de apoio do nível estadual/federal para responder ao evento?")
        q2 = st.checkbox("2. Perfil Clínico-Epidemiológico: Há indícios de alteração no comportamento epidemiológico ou clínico do agravo?")
        
        # Bloco 2: Perguntas Condicionais
        st.markdown("**BLOCO 2: Monitoramento Condicional**")
        q3 = st.checkbox("3. Impacto Assistencial: Os serviços de saúde apresentam sinais de sobrecarga ou dificuldades operacionais?")
        q4 = st.checkbox("4. Disseminação Geográfica: Existe risco iminente de ampliação da transmissão ou eventos de massa recentes/previstos?")
        q5 = st.checkbox("5. Vulnerabilidade: O município registra cobertura vacinal abaixo de 90% para Influenza/COVID-19 nos grupos prioritários?")
        
        if st.button("Submeter Avaliação"):
            # Regra de Decisão do Algoritmo
            bloco1_sim = any([q1, q2])
            bloco2_sim_count = sum([q3, q4, q5])
            
            if bloco1_sim:
                st.error("🚨 ALERTA: Monitoramento Estadual Ativado Imediatamente! (Bloco 1 atendeu à condição)")
            elif bloco2_sim_count >= 2:
                st.warning("⚠️ EVENTO MONITORADO: Sinal classificado como Evento Monitorado (Bloco 2 atendeu a 2 ou mais condições)")
            else:
                st.success("✅ O evento não ativou os gatilhos de monitoramento no momento.")
    else:
        st.write("Sem municípios de Mato Grosso em alerta na semana epidemiológica atual para avaliar.")

# ==========================================
# MÓDULO 3: MONITORAMENTO CONTINUADO
# ==========================================
elif menu == "Módulo 3: Monitoramento Continuado":
    st.header("Módulo 3: Planilha de Avaliação de Risco do Estado")
    st.info("Prazo limite de conferência: Terça-feira, às 16h. Classificação de Risco pelo CIEVS MT.")
    
    municipios_veridicos = df_avisos_mt["Município?"].tolist() if not df_avisos_mt.empty else ["Nenhum município verídico nesta semana"]
    
    # Formulário para a Área Técnica e CIEVS atribuir o risco
    with st.form("form_matriz_risco"):
        municipio_risco = st.selectbox("Município Verídico (Confirmado via Avaliação)", municipios_veridicos)
        incerteza = st.slider("Grau de Incerteza (1 a 5)", 1, 5)
        impacto = st.slider("Impacto no Serviço (1 a 5)", 1, 5)
        vulnerabilidade = st.slider("Vulnerabilidade do Território (1 a 5)", 1, 5)
        
        nivel_risco = st.radio("Nível de Risco Atribuído", ["Baixo Risco", "Risco Médio", "Alto Risco"], horizontal=True)
        
        submetido_risco = st.form_submit_button("Salvar na Matriz de Risco")
        
        if submetido_risco and municipio_risco != "Nenhum município verídico nesta semana":
            st.success(f"Risco de {municipio_risco} atualizado para {nivel_risco}! Esta classificação determinará a permanência no painel.")

# ==========================================
# MÓDULO 4: RESPOSTA E COMUNICAÇÃO DE RISCO
# ==========================================
elif menu == "Módulo 4: Resposta e Comunicação":
    st.header("Módulo 4: Instrumento Oficial de Resposta e Comunicação")
    st.info("Ação Imediata para eventos com classificação de Risco Médio ou Alto.")
    
    # Campos exigidos no Plano de Ação
    with st.form("form_resposta"):
        st.subheader("Registro de Ação Deflagrada no Território")
        
        col1, col2 = st.columns(2)
        with col1:
            status_evento = st.selectbox("Situação Atual do Evento", ["Em Monitoramento", "Encerrado", "Reavaliado"])
            tipo_documento = st.selectbox("Tipo de Documento Emitido", [
                "Nenhum", "Nota Informativa", "Alerta Epidemiológico", 
                "Nota Técnica Conjunta", "Informe Situacional"
            ])
            data_emissao = st.date_input("Data de Emissão do Documento")
            
        with col2:
            atores = st.multiselect("Atores Envolvidos", [
                "CIEVS Estadual", "Escritórios Regionais", 
                "Área Técnica Central de Vírus Respiratórios", "Ascom/SES-MT"
            ])
            
        acoes_adotadas = st.text_area("Descrição sintética das ações de resposta (ex: remanejamento de antivirais, apoio logístico, ERR):")
        
        salvar_resposta = st.form_submit_button("Registrar no Banco de Dados Estadual")
        
        if salvar_resposta:
            st.success("Ação de resposta salva com sucesso no repositório de vigilância de Mato Grosso!")