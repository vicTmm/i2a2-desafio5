from __future__ import annotations

import logging

from agents.specialized_agents import CommunicationAgent, EventAgent, RiskAgent, WeatherAgent
from domain import DEFAULT_HORIZON_DAYS, SUPPORTED_HORIZONS, AgentStep, Customer, DataSource, PipelineResult
from tools.weather_tool import WeatherTool
from message_validation import review_communications


logger = logging.getLogger("insurance_pipeline")


def run_insurance_pipeline(
    client_data: Customer | dict,
    weather_tool: WeatherTool | None = None,
    source: DataSource | str = DataSource.LIVE,
    scenario: str | None = None,
    horizon_days: int = DEFAULT_HORIZON_DAYS,
) -> PipelineResult:
    if horizon_days not in SUPPORTED_HORIZONS:
        raise ValueError(f"Horizonte inválido: {horizon_days}")
    customer = client_data if isinstance(client_data, Customer) else Customer.model_validate(client_data)
    selected_source = source if isinstance(source, DataSource) else DataSource(source)
    logger.info("Início da análise do cliente %s", customer.id)

    weather_agent = WeatherAgent(weather_tool=weather_tool)
    event_agent = EventAgent()
    risk_agent = RiskAgent()
    communication_agent = CommunicationAgent()
    steps: list[AgentStep] = []

    forecast, source_label = weather_agent.run(customer, selected_source, scenario, horizon_days)
    steps.append(
        AgentStep(
            agent=weather_agent.name,
            summary=f"Coletou uma previsão de {len(forecast.days)} dias em {source_label}.",
        )
    )

    events = event_agent.run(forecast)
    event_summary = f"Identificou {len(events)} evento(s) relevante(s)." if events else "Não identificou eventos relevantes."
    steps.append(AgentStep(agent=event_agent.name, summary=event_summary))

    risk = risk_agent.run(customer, forecast)
    communication_decision = (
        "Recomenda o envio de uma comunicação preventiva ao segurado."
        if risk.notify
        else "Não recomenda comunicação preventiva para este segurado."
    )
    steps.append(
        AgentStep(
            agent=risk_agent.name,
            summary=f"Classificou o risco como {risk.level.name}. {communication_decision}",
        )
    )

    communications = None
    communication_review = None
    message_source = None
    if risk.notify:
        communications, message_source = communication_agent.run(customer, risk)
        communication_review = review_communications(communications)
        communication_summary = f"Gerou mensagens para SMS, WhatsApp e e-mail com {message_source}."
    else:
        communication_summary = "Não gerou mensagens, pois não há necessidade de comunicação preventiva."
    steps.append(AgentStep(agent=communication_agent.name, summary=communication_summary))

    logger.info("Fim da análise do cliente %s. Risco: %s", customer.id, risk.level.name)
    return PipelineResult(
        customer=customer,
        forecast=forecast,
        risk=risk,
        source=selected_source,
        source_label=source_label,
        source_status=(
            "Cenário controlado carregado"
            if selected_source == DataSource.DEMO
            else "Dados obtidos com sucesso"
        ),
        scenario=scenario if selected_source == DataSource.DEMO else None,
        events=events,
        communications=communications,
        communication_review=communication_review,
        steps=steps,
        message=communications.sms if communications else None,
        message_source=message_source,
    )


MAX_MESSAGE_LENGTH = 160
