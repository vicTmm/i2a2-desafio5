from crewai import Agent
from tools.weather_tool import WeatherTool

class InsuranceAgents:
    def meteorologist_agent(self):
        return Agent(
            role="Especialista em Meteorologia",
            goal="Analisar as condições climáticas atuais e previsões para uma localização específica.",
            backstory=(
                "Você é um meteorologista experiente, capaz de interpretar dados climáticos "
                "e identificar padrões que possam representar perigo, como chuvas fortes, granizo ou ventos intensos."
            ),
            verbose=True,
            allow_delegation=False,
            tools=[WeatherTool()]
        )
        
    def risk_analyst_agent(self):
        return Agent(
            role="Analista de Risco de Seguros",
            goal="Cruzar dados meteorológicos com os perfis de clientes para identificar riscos e decidir a necessidade de notificação.",
            backstory=(
                "Com anos de experiência em análise de risco em uma seguradora, você entende perfeitamente "
                "quais eventos climáticos afetam quais tipos de seguros (ex: chuva forte para residências, granizo para automóveis). "
                "Sua missão é evitar perdas tanto para o cliente quanto para a seguradora."
            ),
            verbose=True,
            allow_delegation=False
        )
        
    def communication_agent(self):
        return Agent(
            role="Especialista em Comunicação com o Cliente",
            goal="Escrever mensagens de alerta empáticas, claras e preventivas para clientes em áreas de risco.",
            backstory=(
                "Você trabalha no departamento de relacionamento com o cliente. Seu tom de voz é amigável, "
                "tranquilizador e proativo. Você sabe orientar as pessoas sobre o que fazer em caso de alertas climáticos "
                "sem causar pânico."
            ),
            verbose=True,
            allow_delegation=False
        )
