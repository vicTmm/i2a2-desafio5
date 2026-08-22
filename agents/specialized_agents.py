from __future__ import annotations

import logging
import os

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

from config import GEMINI_MODEL, GOOGLE_API_KEY
from domain import (
    ClimateEvent,
    CommunicationBundle,
    Customer,
    DataSource,
    RiskAssessment,
    WeatherForecast,
)
from risk_engine import assess_risk
from tools.scenario_tool import ScenarioTool
from tools.weather_tool import WeatherTool


logger = logging.getLogger("insurance_agents")
MAX_SMS_LENGTH = 160
WEATHER_EVENT_NAMES = {
    65: "chuva forte",
    82: "pancadas violentas",
    95: "tempestade",
    96: "tempestade com granizo",
    99: "tempestade com granizo forte",
}


class WeatherAgent:
    name = "Agente meteorológico"

    def __init__(
        self,
        weather_tool: WeatherTool | None = None,
        scenario_tool: ScenarioTool | None = None,
    ) -> None:
        self.weather_tool = weather_tool or WeatherTool()
        self.scenario_tool = scenario_tool or ScenarioTool()

    def run(
        self,
        customer: Customer,
        source: DataSource,
        scenario: str | None,
    ) -> tuple[WeatherForecast, str]:
        if source == DataSource.DEMO:
            selected = scenario or "Granizo"
            return self.scenario_tool.get_forecast(selected), f"Cenário simulado: {selected}"
        return self.weather_tool.get_forecast(customer.latitude, customer.longitude), "Open-Meteo ao vivo"


class EventAgent:
    name = "Agente de eventos"

    def run(self, forecast: WeatherForecast) -> list[ClimateEvent]:
        events: list[ClimateEvent] = []
        for day in forecast.days:
            if day.weather_code in WEATHER_EVENT_NAMES:
                events.append(
                    ClimateEvent(
                        name=WEATHER_EVENT_NAMES[day.weather_code],
                        detail=f"Código meteorológico {day.weather_code}.",
                        date=day.date,
                    )
                )
            if day.precipitation_mm >= 5:
                events.append(
                    ClimateEvent(
                        name="chuva relevante",
                        detail=f"Precipitação prevista de {day.precipitation_mm:.1f} mm.",
                        date=day.date,
                    )
                )
            if day.max_wind_kmh >= 30:
                events.append(
                    ClimateEvent(
                        name="vento relevante",
                        detail=f"Vento máximo previsto de {day.max_wind_kmh:.1f} km/h.",
                        date=day.date,
                    )
                )
        return events


class RiskAgent:
    name = "Agente de risco"

    def run(self, customer: Customer, forecast: WeatherForecast) -> RiskAssessment:
        return assess_risk(customer.tipo_seguro, forecast)


class CommunicationAgent:
    name = "Agente de comunicação"

    @staticmethod
    def _fit_sms(message: str) -> str:
        compact = " ".join(message.split())
        if len(compact) <= MAX_SMS_LENGTH:
            return compact
        return compact[: MAX_SMS_LENGTH - 1].rstrip(" ,.;:-") + "…"

    def _fallback(self, customer: Customer, risk: RiskAssessment) -> CommunicationBundle:
        hazard = risk.hazards[0] if risk.hazards else "condições climáticas adversas"
        if "Automóvel" in customer.tipo_seguro:
            action = "Proteja o veículo em local coberto."
        elif "Residencial" in customer.tipo_seguro:
            action = "Feche as janelas e retire objetos da área externa."
        else:
            action = "Proteja os bens e acompanhe a previsão."

        sms = self._fit_sms(f"Alerta para {customer.cidade}: há {hazard} nas próximas 48 horas. {action}")
        whatsapp = f"Olá, {customer.nome}. Identificamos {hazard} em {customer.cidade}. {action} Este é um alerta preventivo simulado."
        return CommunicationBundle(
            sms=sms,
            whatsapp=whatsapp,
            email_subject=f"Alerta preventivo para {customer.cidade}",
            email_body=f"Olá, {customer.nome}.\n\nA previsão indica {hazard}. {action}\n\nEste é um alerta preventivo simulado.",
        )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def _call_gemini(self, prompt: str, api_key: str) -> CommunicationBundle:
        response = genai.Client(api_key=api_key).models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.3,
                response_mime_type="application/json",
                response_schema=CommunicationBundle,
            ),
        )
        if response.parsed:
            return CommunicationBundle.model_validate(response.parsed)
        if response.text:
            return CommunicationBundle.model_validate_json(response.text)
        raise RuntimeError("O Gemini não retornou as mensagens.")

    def run(self, customer: Customer, risk: RiskAssessment) -> tuple[CommunicationBundle, str]:
        fallback = self._fallback(customer, risk)
        api_key = os.environ.get("GOOGLE_API_KEY", GOOGLE_API_KEY)
        if not api_key:
            return fallback, "modelo local"

        prompt = f"""
Crie três mensagens preventivas em português do Brasil.
Use um tom claro, empático e calmo.
Não use nome, telefone ou outro dado sensível.
O SMS deve ter no máximo 160 caracteres.
Informe que a comunicação é uma simulação.
Cidade: {customer.cidade}
Seguro: {customer.tipo_seguro}
Nível de risco: {risk.level.name}
Motivo: {risk.reason}
"""
        try:
            generated = self._call_gemini(prompt, api_key)
            generated.sms = self._fit_sms(generated.sms)
            generated.whatsapp = f"Olá, {customer.nome}. {generated.whatsapp}"
            generated.email_body = f"Olá, {customer.nome}.\n\n{generated.email_body}"
            return generated, "Gemini"
        except Exception:
            logger.exception("O Gemini falhou. O agente usará as mensagens locais.")
            return fallback, "modelo local"
