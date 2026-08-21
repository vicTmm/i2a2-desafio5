import os
import json
import logging
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential
from tools.weather_tool import WeatherTool
from config import GEMINI_MODEL, GOOGLE_API_KEY

# Configuração do Logging Profissional
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("InsuranceAgents")

# Definição do Esquema Estruturado (Pydantic) para o Analista de Risco
class RiskAssessment(BaseModel):
    notificar: bool = Field(description="Verdadeiro se o cliente deve ser notificado, Falso caso contrário.")
    nivel_risco: str = Field(description="Nível do risco detectado (BAIXO, MEDIO, ALTO).")
    motivo: str = Field(description="Justificativa técnica da decisão cruzando clima e tipo de seguro.")

# Decorador de Retry para lidar com falhas de rede/API
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def call_gemini(client, model, contents, response_schema=None):
    logger.info(f"Chamando API Gemini (Modelo: {model})")
    
    config = types.GenerateContentConfig(temperature=0.2)
    if response_schema:
        config.response_mime_type = "application/json"
        config.response_schema = response_schema
        
    return client.models.generate_content(
        model=model,
        contents=contents,
        config=config
    )

def run_insurance_pipeline(client_data):
    """
    Executa os agentes com logs, retentativas e saídas estruturadas.
    """
    logger.info(f"--- Iniciando pipeline para o cliente: {client_data['nome']} ---")
    client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY", GOOGLE_API_KEY))
    weather_tool = WeatherTool()

    # --- AGENTE 1: Meteorologista ---
    try:
        weather_data = weather_tool._run(client_data['latitude'], client_data['longitude'])
        logger.info("Dados meteorológicos coletados com sucesso.")
    except Exception as e:
        logger.error(f"Falha na coleta de dados meteorológicos: {str(e)}")
        raise e
    
    prompt_meteorologist = f"""
    Você é um Especialista em Meteorologia. 
    Analise as condições climáticas atuais e previsões para a localização do cliente:
    Cidade: {client_data['cidade']}, Latitude: {client_data['latitude']}, Longitude: {client_data['longitude']}.
    
    Dados brutos da ferramenta meteorológica:
    {weather_data}
    
    Forneça um relatório claro focando em se há previsão de chuvas fortes, ventos fortes ou granizo.
    """
    
    response_met = call_gemini(client, GEMINI_MODEL, prompt_meteorologist)
    meteorologist_report = response_met.text
    logger.info("Relatório do Meteorologista gerado.")
    
    # --- AGENTE 2: Analista de Risco (Saída Estruturada em JSON) ---
    prompt_risk = f"""
    Você é um Analista de Risco de Seguros.
    Cruze o relatório meteorológico com o perfil do cliente para identificar riscos.
    
    Cliente: {client_data['nome']}
    Tipo de Seguro: {client_data['tipo_seguro']}
    Relatório Meteorológico:
    {meteorologist_report}
    
    Regras:
    - Seguro Automóvel: risco alto com granizo, alagamentos ou ventos intensos.
    - Seguro Residencial: risco alto com ventos intensos ou chuvas extremas.
    
    Gere uma análise estritamente no formato JSON solicitado.
    """
    
    response_risk = call_gemini(client, GEMINI_MODEL, prompt_risk, response_schema=RiskAssessment)
    risk_report_json = response_risk.text
    
    try:
        # Pega a string JSON retornada pelo modelo e transforma em dicionário Python
        risk_data = json.loads(risk_report_json)
        logger.info(f"Análise de Risco concluída. Notificar: {risk_data['notificar']} (Risco: {risk_data['nivel_risco']})")
    except json.JSONDecodeError:
        logger.error("Falha ao decodificar a saída estruturada do Analista de Risco.")
        risk_data = {"notificar": False, "nivel_risco": "DESCONHECIDO", "motivo": "Erro no processamento da análise de risco."}
    
    # --- AGENTE 3: Comunicador ---
    if risk_data['notificar']:
        prompt_communicator = f"""
        Você é um Especialista em Comunicação com o Cliente.
        O cliente {client_data['nome']} foi classificado com risco {risk_data['nivel_risco']} devido a: {risk_data['motivo']}.
        
        Crie uma mensagem empática, clara e preventiva. Inclua uma dica relacionada ao tipo de seguro ({client_data['tipo_seguro']}).
        A mensagem deve ser um SMS amigável.
        """
        response_comm = call_gemini(client, GEMINI_MODEL, prompt_communicator)
        final_message = response_comm.text
        logger.info("Mensagem de comunicação preventiva gerada.")
    else:
        final_message = "Nenhuma mensagem gerada. Cliente seguro e sem riscos identificados."
        logger.info("Nenhuma mensagem necessária para este cliente.")
    
    return (
        f"**1. Previsão do Tempo (Meteorologista):**\n{meteorologist_report}\n\n"
        f"---\n**2. Análise de Risco (Estruturada JSON):**\n```json\n{json.dumps(risk_data, indent=2, ensure_ascii=False)}\n```\n\n"
        f"---\n**3. Mensagem Final Enviada:**\n{final_message}"
    )
