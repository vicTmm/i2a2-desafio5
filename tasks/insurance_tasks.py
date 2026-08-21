from crewai import Task

class InsuranceTasks:
    def weather_analysis_task(self, agent, client_data):
        return Task(
            description=(
                f"Busque a previsão do tempo atual e para o dia de hoje na localização do cliente: "
                f"Cidade: {client_data['cidade']}, Latitude: {client_data['latitude']}, Longitude: {client_data['longitude']}. "
                f"Forneça um relatório claro sobre se há previsão de chuvas fortes (>10mm), ventos fortes (>40km/h), granizo ou tempestades."
            ),
            expected_output="Um relatório meteorológico detalhado focado em condições severas para as coordenadas fornecidas.",
            agent=agent
        )
        
    def risk_assessment_task(self, agent, client_data):
        return Task(
            description=(
                f"Baseado no relatório meteorológico, analise se o cliente {client_data['nome']} corre risco. "
                f"O cliente possui o seguro do tipo: {client_data['tipo_seguro']}. "
                f"Regras: \n"
                f"- Seguro Automóvel: risco alto com granizo, alagamentos (chuva forte) ou ventos intensos (queda de árvores).\n"
                f"- Seguro Residencial: risco alto com ventos muito intensos (destelhamento) ou chuvas extremas.\n"
                f"Conclua explicitamente se uma notificação deve ser enviada (Sim/Não) e qual o motivo."
            ),
            expected_output="Um veredito claro de 'Notificar: Sim/Não' seguido da justificativa baseada nas regras de negócio e no tipo de seguro.",
            agent=agent
        )
        
    def message_generation_task(self, agent, client_data):
        return Task(
            description=(
                f"Com base na análise de risco, se a decisão foi 'Notificar: Sim', crie uma mensagem personalizada para "
                f"o cliente {client_data['nome']}. "
                f"A mensagem deve ser enviada por SMS (curta, máx 160 caracteres) ou WhatsApp (um pouco mais detalhada). "
                f"Inclua uma dica preventiva relacionada ao tipo de seguro ({client_data['tipo_seguro']}). "
                f"Se a decisão foi 'Notificar: Não', simplesmente retorne 'Nenhuma mensagem gerada. Cliente seguro.'."
            ),
            expected_output="O texto da mensagem final a ser enviada ao cliente, ou o aviso de que não é necessário envio.",
            agent=agent
        )
