import os
import unittest
from unittest.mock import patch

from crew_orchestrator import MAX_MESSAGE_LENGTH, run_insurance_pipeline
from domain import DailyWeather, WeatherForecast


class FakeWeatherTool:
    def get_forecast(self, latitude: float, longitude: float, horizon_days: int = 3) -> WeatherForecast:
        return WeatherForecast(
            timezone="America/Sao_Paulo",
            days=[
                DailyWeather(
                    date="2026-08-21",
                    weather_code=96,
                    precipitation_mm=12,
                    max_wind_kmh=45,
                )
            ],
        )


class PipelineTest(unittest.TestCase):
    def test_pipeline_uses_local_message_without_api_key(self) -> None:
        customer = {
            "id": 10,
            "nome": "Cliente Teste",
            "cidade": "São Paulo, SP",
            "latitude": -23.5,
            "longitude": -46.6,
            "tipo_seguro": "Automóvel",
            "telefone": "+5511999999999",
        }
        with patch.dict(os.environ, {}, clear=True), patch("agents.specialized_agents.GOOGLE_API_KEY", ""):
            result = run_insurance_pipeline(customer, weather_tool=FakeWeatherTool())

        self.assertTrue(result.risk.notify)
        self.assertEqual(result.message_source, "modelo local")
        self.assertLessEqual(len(result.message or ""), MAX_MESSAGE_LENGTH)
        self.assertNotIn(customer["nome"], result.message or "")
        self.assertNotIn(customer["telefone"], result.message or "")
        self.assertEqual(len(result.steps), 4)
        self.assertIsNotNone(result.communications)
        self.assertIn(customer["nome"], result.communications.whatsapp)
        self.assertIn("Recomenda o envio de uma comunicação preventiva", result.steps[2].summary)
        self.assertNotIn("notify", result.steps[2].summary)
        self.assertNotIn("True", result.steps[2].summary)


if __name__ == "__main__":
    unittest.main()
